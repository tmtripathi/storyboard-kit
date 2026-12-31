"""Finds when each phrase is spoken, and times scenes and on-screen items to it. Standard library only."""
import array, math, re, wave

STOP = {"that", "this", "with", "from", "then", "them", "they", "their", "have", "will", "what", "when", "into", "your", "ours", "each", "every", "before", "after"}


def phrases(text):
    return [p.strip() for p in re.findall(r"[^.?!,;:]+(?:[.,](?=\d)[^.?!,;:]+)*[.?!,;:]*", text) if re.search(r"\w", p)]


def weight(phrase):
    """Rough number of syllables."""
    words = re.findall(r"[a-z']+|\d", phrase.lower())
    return sum(max(1, len(re.findall(r"[aeiouy]+", re.sub(r"e$", "", w)))) for w in words) or 1


def read(path):
    with wave.open(str(path)) as w:
        rate, chans, width, raw = w.getframerate(), w.getnchannels(), w.getsampwidth(), w.readframes(w.getnframes())
    if width != 2:
        raise ValueError(f"{path} must be 16-bit WAV")
    x = array.array("h", raw)
    return (x if chans == 1 else x[::chans]), rate


def write(path, samples, rate):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(rate)
        w.writeframes(samples.tobytes())


def loudness(x, rate):
    """Level of each 10 ms, in dB below the loud parts."""
    h = rate // 100
    e = [math.sqrt(sum(v * v for v in x[i:i + h:3]) / (h / 3)) + 1 for i in range(0, len(x) - h, h)]
    e = [sum(e[max(0, i - 1):i + 2]) / len(e[max(0, i - 1):i + 2]) for i in range(len(e))]
    top = sorted(e)[int(len(e) * .95)] if e else 1
    return [20 * math.log10(v / top) for v in e]


def runs(flags):
    out, i = [], 0
    while i < len(flags):
        j = i
        while j < len(flags) and flags[j] == flags[i]:
            j += 1
        if flags[i]:
            out.append((i, j))
        i = j
    return out


def tidy(src, dst, keep=.38):
    """Cuts silence from both ends and shortens any pause longer than `keep` seconds, in its quiet middle."""
    x, rate = read(src)
    db = loudness(x, rate)
    loud = [i for i, v in enumerate(db) if v > -32]
    if not loud:
        raise ValueError(f"{src} is silent")
    h, a, b = rate // 100, max(0, loud[0] - 5), min(len(db), loud[-1] + 13)
    parts, pos = [], a
    for i, j in runs([v < -34 for v in db[a:b]]):
        if (j - i) / 100 > keep and i > 8 and j < b - a - 8:
            half = int(keep * 50)
            parts.append((pos, a + i + half))
            pos = a + j - half
    parts.append((pos, b))
    out, fade = array.array("h"), rate // 170
    for s, e in parts:
        cut = x[s * h:e * h]
        for k in range(min(fade, len(cut) // 2)):
            cut[k] = int(cut[k] * k / fade)
            cut[-1 - k] = int(cut[-1 - k] * k / fade)
        out.extend(cut)
    write(dst, out, rate)
    return len(out) / rate


def align(path, text):
    """Start time of every phrase: real pauses are matched to punctuation, in order; the rest is estimated."""
    ph = phrases(text)
    x, rate = read(path)
    db = loudness(x, rate)
    quiet = [v < -30 for v in db]
    gaps = [(i, j) for i, j in runs(quiet) if j - i >= 7 and i > 8 and j < len(quiet) - 14]
    voiced, total = [], 0
    for q in quiet:
        total += not q
        voiced.append(total / 100)
    w = [weight(p) for p in ph]
    target = [sum(w[:i + 1]) / sum(w) * (total / 100) for i in range(len(w) - 1)]
    K, G, INF = len(target), len(gaps), 1e9
    cost = [[0] * (G + 1)] + [[INF] * (G + 1) for _ in range(K)]
    back = {}
    for k in range(1, K + 1):
        for g in range(G + 1):
            best = (cost[k - 1][g] + 3, ("miss", g))
            if g:
                best = min(best, (cost[k][g - 1], ("skip", g - 1)))
                s, e = gaps[g - 1]
                fit = ((voiced[s] - target[k - 1]) / .45) ** 2 - min(e - s, 50) / (25 if ph[k - 1][-1] in ".?!" else 40)
                best = min(best, (cost[k - 1][g - 1] + fit, ("use", g - 1)))
            cost[k][g], back[k, g] = best
    starts, k, g = [0.0] * (K + 1), K, G
    while k:
        how, before = back[k, g]
        if how == "skip":
            g = before
            continue
        if how == "use":
            starts[k], g = gaps[before][1] / 100, before
        else:
            starts[k] = next((i / 100 for i, v in enumerate(voiced) if v >= target[k - 1]), len(db) / 100)
        k -= 1
    return ph, [round(s, 2) for s in starts], len(x) / rate


def estimate(text):
    """Timing when there is no audio: about 4.6 syllables a second plus a short pause for each phrase."""
    ph = phrases(text)
    lengths = [weight(p) / 4.6 + .28 for p in ph]
    return ph, [round(sum(lengths[:i]), 2) for i in range(len(ph))], sum(lengths)


def stems(text):
    return {w[:5] for w in re.findall(r"[a-z]{4,}", text.lower()) if w not in STOP}


def place(names, spoken, start, end):
    """A time for each on-screen item: the phrase that mentions it, or an even spread between its neighbours."""
    if not names:
        return []
    at, last = [None] * len(names), -1
    for i, name in enumerate(names):
        keys = stems(name)
        # a new item starts a new phrase, unless there are more items than phrases
        for j in range(0 if last < 0 else last + (len(names) <= len(spoken)), len(spoken)):
            if keys & stems(spoken[j][1]):
                at[i], last = spoken[j][0], j
                break
    first, final = start + .15, max(start + .15, min(end - .9, start + (end - start) * .8))
    if at[0] is None:
        at[0] = first  # never leave the scene empty while the voice starts
    known = [(-1, first - .01)] + [(i, t) for i, t in enumerate(at) if t is not None] + [(len(names), final + .3)]
    for (i, a), (j, b) in zip(known, known[1:]):
        for k in range(i + 1, j):
            at[k] = a + (b - a) * (k - i) / (j - i)
    out = []
    for t in at:  # never two at once, never backwards
        out.append(round(max(t, out[-1] + .16 if out else first), 2))
    return out


def captions(ph, starts, end, limit):
    """Groups phrases into captions of at most `limit` characters, breaking at sentence ends first."""
    groups = []
    for text, at in zip(ph, starts):
        words, step = text.split(), 0
        pieces = [text]
        if len(text) > limit:  # one long phrase: split it evenly by words
            count = math.ceil(len(text) / limit)
            size = math.ceil(len(words) / count)
            pieces = [" ".join(words[i:i + size]) for i in range(0, len(words), size)]
        nxt = min([s for s in starts if s > at] + [end])
        for i, piece in enumerate(pieces):
            groups.append([piece, at + (nxt - at) * i / len(pieces), i == 0])
    out = []
    for piece, at, fresh in groups:
        if out and fresh and len(out[-1][0]) + len(piece) < limit and out[-1][0][-1] not in ".?!":
            out[-1][0] += " " + piece
        else:
            out.append([piece, at])
    return [dict(text=t, start=round(a, 2), end=round(out[i + 1][1] if i + 1 < len(out) else end + .25, 2)) for i, (t, a) in enumerate(out)]
