#!/usr/bin/env python3
"""Generate explainers/exam-prep/*.html from the question data below.

Edit the data here, then run:  python3 scripts/build-exam-prep.py
(Generated pages must not be hand-edited.)

Sources: exam-prep/past-papers/*.pdf (imported from upstream, see UPSTREAM.md).
Every answer was worked out independently. `key` notes record where a paper's own key
(or a graded attempt) disagrees, and why.
"""
import html, pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "explainers" / "exam-prep"

# ---------------------------------------------------------------- SVG helpers
def svg_open(w, h, label):
    return f'<svg class="viz fig" viewBox="0 0 {w} {h}" style="max-width:{w}px" role="img" aria-label="{html.escape(label)}">'

def tri(x, y, up, cls="node", val=None):
    pts = f"{x-16},{y+12} {x+16},{y+12} {x},{y-14}" if up else f"{x-16},{y-12} {x+16},{y-12} {x},{y+14}"
    s = f'<polygon points="{pts}" class="{cls}"/>'
    if val is not None:
        s += f'<text x="{x}" y="{y+(7 if up else -1)}" text-anchor="middle" class="ink">{val}</text>'
    return s

def tree_3x3(leaves, label="MAX root, three MIN nodes, nine leaves"):
    """2-ply tree: MAX root, MIN nodes A1..A3, leaves A11..A33 (left to right)."""
    s = svg_open(560, 210, label)
    R = (280, 26); M = [(100, 100), (280, 100), (460, 100)]
    for i, m in enumerate(M):
        s += f'<line x1="{R[0]}" y1="{R[1]+12}" x2="{m[0]}" y2="{m[1]-12}" class="edge"/>'
        s += f'<text x="{(R[0]+m[0])/2 + (-20 if i == 0 else 8)}" y="{(R[1]+m[1])/2}">A{i+1}</text>'
        for j in range(3):
            lx = m[0] + (j - 1) * 55
            s += f'<line x1="{m[0]}" y1="{m[1]+14}" x2="{lx}" y2="172" class="edge"/>'
            s += f'<text x="{(m[0]+lx)/2 - 22}" y="{(m[1]+172)/2 + 4}" style="font-size:10px">A{i+1}{j+1}</text>'
            s += f'<rect x="{lx-16}" y="172" width="32" height="24" rx="4" class="node"/><text x="{lx}" y="189" text-anchor="middle" class="ink">{leaves[i*3+j]}</text>'
        s += tri(m[0], m[1], False)
    s += tri(*R, True) + '<text x="320" y="30">MAX</text><text x="500" y="104">MIN</text></svg>'
    return s

def tree_bin(leaves, letters=None, label="MAX root, two MIN nodes, four MAX nodes, eight leaves"):
    """3-level binary tree: MAX - MIN - MAX - leaves."""
    s = svg_open(560, 250, label)
    R = (280, 24); M = [(140, 90), (420, 90)]; X = [(70, 160), (210, 160), (350, 160), (490, 160)]
    for i, m in enumerate(M):
        s += f'<line x1="{R[0]}" y1="{R[1]+12}" x2="{m[0]}" y2="{m[1]-12}" class="edge"/>'
    for i, x in enumerate(X):
        m = M[i // 2]
        s += f'<line x1="{m[0]}" y1="{m[1]+14}" x2="{x[0]}" y2="{x[1]-14}" class="edge"/>'
        for j in range(2):
            lx = x[0] + (j * 2 - 1) * 26
            s += f'<line x1="{x[0]}" y1="{x[1]+12}" x2="{lx}" y2="212" class="edge"/>'
            s += f'<rect x="{lx-17}" y="212" width="34" height="24" rx="4" class="node"/><text x="{lx}" y="229" text-anchor="middle" class="ink">{leaves[i*2+j]}</text>'
    s += tri(*R, True)
    for m in M: s += tri(*m, False)
    for x in X: s += tri(*x, True)
    if letters:
        pos = [R, M[0], M[1], X[0], X[1], X[2], X[3]]
        for (x, y), l in zip(pos, letters):
            s += f'<text x="{x+20}" y="{y-6}" class="ink" style="font-weight:700">{l}</text>'
    s += '<text x="10" y="28">MAX</text><text x="10" y="94">MIN</text><text x="10" y="164">MAX</text></svg>'
    return s

def num_tree():
    s = svg_open(560, 200, "Binary tree with nodes numbered 1 to 15 level by level")
    pos = {}
    for k in range(1, 16):
        d = k.bit_length() - 1; i = k - 2 ** d; n = 2 ** d
        pos[k] = (20 + (i + 0.5) * 520 / n, 24 + d * 50)
    for k in range(2, 16):
        p, c = pos[k // 2], pos[k]
        s += f'<line x1="{p[0]}" y1="{p[1]}" x2="{c[0]}" y2="{c[1]}" class="edge"/>'
    for k, (x, y) in pos.items():
        s += f'<circle cx="{x}" cy="{y}" r="13" class="node"/><text x="{x}" y="{y+4}" text-anchor="middle" class="ink" style="font-size:11px">{k}</text>'
    return s + "</svg>"

def grid(rows, cap=None):
    t = '<table class="small" style="width:auto;display:inline-table;margin:4px 12px 4px 0">'
    if cap: t += f'<caption class="small muted">{cap}</caption>'
    for r in rows:
        t += "<tr>" + "".join(f'<td class="num" style="width:30px">{v}</td>' for v in r) + "</tr>"
    return t + "</table>"

ROMANIA = 'Uses the Romania road map and straight-line-distance table (see <a href="../week-02/explained.html#heuristics">week 2</a>).'
FSM1 = ('<div class="tablewrap"><table class="small" style="width:auto"><tr><th>From</th><th>input</th><th>To</th></tr>'
        '<tr><td>→ S1 (start)</td><td>a</td><td>S2</td></tr><tr><td>S2</td><td>a</td><td>S2 (loop)</td></tr>'
        '<tr><td>S2</td><td>b</td><td>S1</td></tr><tr><td>S2</td><td>c</td><td>S4</td></tr>'
        '<tr><td>S4 (accepting)</td><td>d</td><td>S3</td></tr><tr><td>S3</td><td>b</td><td>S4</td></tr>'
        '<tr><td>S3</td><td>a</td><td>S1</td></tr></table></div>'
        '<p class="small muted">Transitions read from the paper\'s diagram; S4 is the accepting state.</p>')

def TF(text, ans, why, pts=None, key=None):
    return dict(text=text, opts=["True", "False"], ans=0 if ans else 1, why=why, pts=pts, key=key)

def MC(text, opts, ans, why, pts=None, key=None, fig=""):
    return dict(text=text, opts=opts, ans="ABCDEFG".index(ans), why=why, pts=pts, key=key, fig=fig)

def NUM(text, why, pts=None, key=None, fig="", hint=None):
    return dict(text=text, opts=None, why=why, pts=pts, key=key, fig=fig, hint=hint)

# ---------------------------------------------------------------- papers
PAPERS = []

PAPERS.append(dict(
  slug="ict-2021", title="In-Class Test, 17 Dec 2021 (with answer key)",
  pdf="exam-prep/past-papers/ICT-2021-12-17-with-answers.pdf",
  intro="The real 2021 in-class test (Dr Artie Basukoski), 90 minutes, 100 points: Part A 10 true/false, Part B 20 multiple choice. "
        "The PDF includes an answer key, but <b>the key has mistakes</b>: Q4, Q9 and Q12 are keyed wrongly and Q15 is flawed. Each is flagged below with the working.",
  sections=[("Part A: True / False", [
    TF("A rational agent chooses whichever action maximizes the expected value of the performance measure given the percept sequence to date.", True,
       "That is the lecture's definition of rationality (week 4).", 1),
    TF("If we interpret Spouse(x, z) as “x is the spouse of z”, the formula ∃x ∀x, y, z Spouse(x, z) ∧ Spouse(y, z) ⇒ x = y means “Everyone can be the spouse of any given person.”", False,
       "The body says: if x and y are both spouses of z, then x = y. That's “everyone has at most one spouse” (monogamy), the opposite of the claim.", 2),
    TF("Move ordering has no effect on Alpha-Beta pruning.", False,
       "Ordering decides how much is pruned: perfect ordering gives O(b<sup>m/2</sup>), worst ordering prunes nothing (week 3). The root <i>value</i> is unaffected.", 1),
    TF("This table is a valid discrete probability distribution: P(x = −5) = 0.5, P(x = 6) = 0.25, P(x = 9) = 0.25.", True,
       "All probabilities are in [0, 1] and they sum to 1. Values of x may be negative; only the probabilities are constrained.", 1),
    TF("A and B are independent when P(A | B) = P(A).", True,
       "Knowing B doesn't change the probability of A. Equivalently P(A ∧ B) = P(A)P(B).", 1),
    TF("A perceptron can model any logical function.", False,
       "A single perceptron draws one line, so it can't do XOR (not linearly separable). You need a hidden layer (week 8).", 1),
    TF("Learning in Neural Networks happens through the adjustment of the weights.", True,
       "Training changes weights and biases (gradient descent/backprop).", 1),
    TF("Voice assistants such as Siri and Cortana are now good at coping with embedded sentences.", False,
       "Keyed False in 2021: nested/embedded clauses were a known weakness of assistants then. (LLM-based assistants have improved since, so read this as of 2021.)", 1),
    TF("In computer vision applications, classification is more difficult than object segmentation.", False,
       "Difficulty increases classification → localisation → detection → segmentation (week 9).", 1),
    TF("A typical automatic feature extraction and classification system consists of an input layer, convolution and pooling layers, and finally a fully connected output layer.", True,
       "That's a CNN (week 9).", 1),
  ]), ("Part B: Multiple choice", [
    MC("Given b = branching factor and d = depth, what are the time and space complexity of DFS?",
       ["Time O(b<sup>d</sup>), Space O(b<sup>d</sup>)", "Time O(bd), Space O(b<sup>d</sup>)", "Time O(b<sup>d</sup>), Space O(bd)", "Time O(bd), Space O(bd)"], "C",
       "DFS is exponential in time but <b>linear in space</b>: it stores only the current path plus siblings. The lecture writes O(b<sup>m</sup>) / O(bm) with m = maximum depth; with d in its place, that's option C.", 3),
    MC("Which task-environment description best characterises playing a game of tennis?",
       ["Partially observable, stochastic, sequential, dynamic, continuous, multi-agent.",
        "Partially observable, stochastic, sequential, dynamic, continuous, single agent.",
        "Partially observable, deterministic, sequential, static, discrete, single agent.",
        "Fully observable, stochastic, episodic (every point is separate), dynamic, continuous, multi-agent."], "D",
       "The key follows the Russell &amp; Norvig solutions: you can see the court and ball (fully observable), the ball's bounce is uncertain (stochastic), each point starts afresh (episodic), it moves while you think (dynamic), positions and speeds are continuous, and there's an opponent (multi-agent).", 3,
       key="Debatable: a strong argument exists for A (you can't see spin or the opponent's intention; earlier points affect fatigue and tactics). In the test, go with the textbook classification (D) and remember why: “every point is separate”."),
    MC("A robot tries to navigate out of a maze. It can turn to face N, E, S or W, and will stop before hitting a wall. How large is the state space?",
       ["Infinite", "O(b<sup>d</sup>)", "O(bd)", "O(d<sup>b</sup>)"], "A",
       "This is Russell &amp; Norvig exercise 3.7: the robot's position is a <b>continuous</b> coordinate, so there are infinitely many states. (The exercise then abstracts to intersections to make it finite.)", 3),
    MC("What is the sequence of nodes visited during Breadth-First Search?",
       ["1,2,4,8,9,3,6,12,5,10,7,14,11,15", "1,4,8,9,5,10,11,3,6,12,13,7,14,15", "1,2,4,5,8,9,10,11,6,7,12,13,14,15", "1,2,3,4,5,6,7,8,9,10,11,12,13,14,15"], "D",
       "BFS expands level by level, left to right: 1 | 2 3 | 4 5 6 7 | 8 … 15.", 3,
       key="The paper's key says <b>B</b>, which is wrong: B isn't a breadth-first order (it skips 2 and dives depth-first). Mock ICT 2 asks the same tree for <i>DFS</i>, whose answer is 1,2,4,8,9,5,10,11,3,6,12,13,7,14,15.",
       fig=num_tree()),
    MC("State 1 is the start; each state k has successors 3k, 3k + 1, 3k + 2 (so 1 → 3, 4, 5 and 3 → 9, 10, 11). Which is the order of nodes visited by depth-first search to a depth of 2?",
       ["1,3,4,5,9,10,11,12,13,14,15,16,17", "1,3,9,10,11,4,12,13,14,5,15,16,17", "1,3,9,10,11,4,12,13,14,5,15,16,17 (printed twice)", "1,3,9,5,8,10,11,12,13,14,15,16,17"], "B",
       "DFS goes deep first: 1 → 3 → its children 9, 10, 11 (depth limit reached) → back to 4 → 12, 13, 14 → 5 → 15, 16, 17. Option A is the BFS order. (Options B and C are printed identically on the paper.)", 7),
    MC("Graph: A → B costs 1, A → C costs 1, B → G costs 3, C → G costs 2 (A start, G goal). Which heuristic is <b>not</b> admissible?",
       ["h(B) = 3, h(C) = 4", "h(B) = 3, h(C) = 2", "h(B) = 2, h(C) = 1", "h(B) = 2, h(C) = 0"], "A",
       "True costs to the goal: h*(B) = 3, h*(C) = 2. Admissible means h ≤ h*. Option A has h(C) = 4 > 2, so it overestimates. The others never exceed the true costs.", 5,
       key="No answer is printed on the paper for this question; A is the worked answer."),
    MC("A* from Sibiu to Bucharest with the straight-line heuristic. Which is the correct f(x) = g(x) + h(x) for the given nodes?",
       ["Rimnicu Vilcea [193 + 97], Pitesti [98 + 101]", "Fagaras [0 + 178], Bucharest [211 + 0]", "Rimnicu Vilcea [80 + 193], Pitesti [177 + 98]", "Fagaras [253 + 99], Bucharest [178 + 0]"], "C",
       "g is the road distance so far, h the straight-line estimate: RV = 80 + 193 = 273; Pitesti = (80 + 97) + 98 = 177 + 98 = 275. " + ROMANIA, 5),
    MC("In this game tree (MAX root, MIN, MAX, leaves), what is the value at the root?",
       ["100", "20", "12", "8"], "C",
       "MAX nodes: max(20, 4) = 20, max(2, 1) = 2, max(100, 8) = 100, max(6, 12) = 12. MIN nodes: min(20, 2) = 2, min(100, 12) = 12. Root MAX: max(2, 12) = <b>12</b>.", 4,
       fig=tree_bin([20, 4, 2, 1, 100, 8, 6, 12])),
    MC("Which branches in this game tree will be pruned by alpha-beta (left to right)?",
       ["A2, A3", "A12, A13, A22, A23, A32, A33", "A22, A23, A32, A33", "A23, A32, A33"], "D",
       "MIN₁ = min(13, 12, 3) = 3, so α = 3. MIN₂: leaf 6 > 3, keep going; leaf 2 ≤ 3, so prune <b>A23</b>. MIN₃: leaf 1 ≤ 3, so prune <b>A32, A33</b>. Root = 3.", 5,
       key="The key says <b>C</b>, which is wrong: A22 (value 2) must be examined because the first leaf, 6, is above α. This is the same tree as your week-4 tutorial; step through it with the “Tutorial tree” button in the <a href=\"../week-03/explained.html#alphabeta\">alpha-beta widget</a>.",
       fig=tree_3x3([13, 12, 3, 6, 2, 4, 1, 2, 9])),
    MC("What is the CNF of (P ⇒ P) ⇔ Q?",
       ["(P ∨ ¬P ∨ ¬Q) ∧ (¬P ∨ Q) ∧ (P ∨ Q)", "(¬P ∨ ¬Q) ∧ (¬P ∨ Q) ∧ (P ∨ Q)", "(P ∧ ¬Q) ∨ (¬P ∧ Q) ∨ (P ∧ Q)", "(P ∧ ¬P) ∨ (¬Q ∧ ¬P) ∨ (Q ∧ P)"], "A",
       "Eliminate ⇔: ((P⇒P) ⇒ Q) ∧ (Q ⇒ (P⇒P)). Eliminate ⇒: (¬(¬P ∨ P) ∨ Q) ∧ (¬Q ∨ ¬P ∨ P). De Morgan: ((P ∧ ¬P) ∨ Q) ∧ (¬Q ∨ ¬P ∨ P). Distribute: (P ∨ Q) ∧ (¬P ∨ Q) ∧ (P ∨ ¬P ∨ ¬Q). That's A (C and D aren't even CNF). Sanity check: P ⇒ P is always true, so the sentence is equivalent to Q, and A simplifies to Q.", 5),
    MC("Premises: 1. A ⇒ C, 2. A ⇒ B, 3. C ⇒ D. Which can be proven by propositional resolution?",
       ["A ∨ B", "B ∨ C", "¬C ∨ B", "D ∨ ¬C"], "D",
       "Premise 3 in CNF is ¬C ∨ D, which is exactly option D (add its negation C ∧ ¬D and resolve to □). The others aren't entailed: e.g. all of A, B, C, D false satisfies the premises but makes A ∨ B and B ∨ C false.", 6),
    MC("Joint distribution P(X, Y) with x ∈ {2, 4, 6}, y ∈ {1, 3, 9}: row x=2: 0.13, 0.04, 0.08; row x=4: 0.25, 0.25, 0.00; row x=6: 0.13, 0.04, 0.08. What is P(X &lt; 6, Y &lt; 9)?",
       ["0.625", "0.67", "0.8", "0.75"], "B",
       "Add the cells with x ∈ {2, 4} and y ∈ {1, 3}: 0.13 + 0.04 + 0.25 + 0.25 = <b>0.67</b>. (The table sums to 1.00, so no normalising is needed.)", 5,
       key="The key says <b>A (0.625)</b>, which doesn't follow from the table. 0.625 = 0.5/0.8 would be a <i>conditional</i> probability, which isn't what's asked."),
    MC("P(cloudy start) = 0.4, P(rain) = 0.1, P(cloudy | rain) = 0.5. What is P(rain | cloudy)?",
       ["0.125", "0.6", "0.5", "0.15"], "A",
       "Bayes' rule: P(R | C) = P(C | R)P(R) / P(C) = 0.5 × 0.1 / 0.4 = <b>0.125</b>.", 4),
    MC("Perceptron with w₁ = w₂ = 2 and output 1 if 2x₁ + 2x₂ + b ≥ 0 (else 0). Which bias makes it an OR gate for binary inputs?",
       ["b = −2.1", "b = −1.1", "b = 0", "b = 0.5"], "B",
       "Need (0,0) → 0: b &lt; 0. Need (1,0) → 1: 2 + b ≥ 0, so b ≥ −2. So −2 ≤ b &lt; 0, and only −1.1 fits. (−2.1 gives AND: only 4 − 2.1 ≥ 0.)", 5),
    MC("Perceptron with weights −1, −1 and output 1 if Σ wᵢxᵢ &gt; threshold, else 0; threshold = −0.5. Which logical function does it model?",
       ["AND", "OR", "XOR", "NAND"], "D",
       "Work it out: (0,0): 0 &gt; −0.5 gives 1. (1,0) or (0,1): −1 &gt; −0.5 is false, giving 0. (1,1): −2, giving 0. Output 1 only for (0,0), which is <b>NOR</b>.", 5,
       key="<b>Flawed question.</b> Computed exactly as printed, the perceptron is NOR, which isn't an option. The key's NAND (1, 1, 1, 0) would need e.g. weights −1, −1 with threshold −1.5. If this appears in your test, compute the truth table and state your reasoning."),
    MC("Which logical function does this MLP model (binary inputs)? Hidden unit h₁: inputs A, B, weights 1, 1, threshold 1. Hidden unit h₂: input C, weight −1, threshold 0. Output: h₁, h₂, weights 1, 1, threshold 2. Unit fires if Σ wᵢxᵢ ≥ threshold.",
       ["A ∧ B ∧ C", "A ∧ B ∨ ¬C", "A ∨ ¬B ∧ ¬C", "(A ∨ B) ∧ ¬C"], "D",
       "h₁ fires when A + B ≥ 1, i.e. A ∨ B. h₂ fires when −C ≥ 0, i.e. ¬C. Output fires when h₁ + h₂ ≥ 2, i.e. both: <b>(A ∨ B) ∧ ¬C</b>.", 6,
       key="The paper prints the rule as “fires if Σ &gt; threshold”. With a strict &gt;, h₂ and the output could never fire, so the intended reading must be ≥ (as above), which gives the keyed answer D."),
    MC("Which string is <b>not</b> accepted by the FSM?",
       ["aacdbdb", "ababacdaac", "aaaacdaab", "ababacdbdb"], "C",
       "Trace each one: A ends S2 –c→ S4 –d→ S3 –b→ S4 –d→ S3 –b→ <b>S4</b> ✓; B ends … –c→ S4 –d→ S3 –a→ S1 –a→ S2 –c→ <b>S4</b> ✓; C ends … S3 –a→ S1 –a→ S2 –b→ <b>S1</b> ✗; D ends … –b→ <b>S4</b> ✓.", 4,
       fig=FSM1),
    MC("Which binary number can be generated by the FSM drawn on page 9 of the PDF?",
       ["111001011011001101", "000111000110001100", "111100011110011101", "101010101010101010"], "A",
       "The keyed answer is A. Trace each candidate through the machine's transitions and check it ends in the accepting state f.", 4,
       key="The scanned diagram is too small to re-derive this one reliably, so the key's answer (A) is shown <b>without</b> independent verification. Open the PDF and trace it yourself."),
    MC("Image (5 × 5): 11100 / 01110 / 00111 / 00110 / 01100. Feature map (3 × 3): 353 / 245 / 243. Which 3 × 3 filter produced it (stride 1, no padding)?",
       ["100 / 111 / 010", "010 / 111 / 010", "101 / 111 / 010", "101 / 101 / 010"], "B",
       "Compute each candidate at the top-left: the “plus” filter B gives 1 + 1 + 1 + 0 + 0 = 3, and the full map (checked by computation) is [3 5 3 / 2 4 5 / 2 4 3]. The others give A: [3 5 4 / …], C: [4 5 4 / …], D: [3 4 3 / …].", 4),
    MC("2 × 2 max-pooling (stride 2) on the map 9 3 22 66 / 0 34 70 38 / 12 12 9 2 / 12 12 45 6?",
       ["34 70 / 12 45", "12 49 / 12 12", "9 66 / 12 6", "34 38 / 12 6"], "A",
       "max(9, 3, 0, 34) = 34; max(22, 66, 70, 38) = 70; max(12, 12, 12, 12) = 12; max(9, 2, 45, 6) = 45.", 3),
  ])]))

PAPERS.append(dict(
  slug="mock-2022", title="Mock Test (Dec 2022)",
  pdf="exam-prep/past-papers/Mock-Test-2022.pdf",
  intro="A one-page screenshot of the 2022 Blackboard mock (10 questions, 31 points). Its description says the full test had “10 T/F questions, and 20 multiple choice and enter a value questions”. There's no key; all answers here are worked out.",
  sections=[("Questions", [
    MC("Image 11100 / 01110 / 00111 / 00110 / 01100 and feature map 353 / 245 / 243. Which filter?",
       ["100 / 111 / 010", "101 / 111 / 010", "010 / 111 / 010", "101 / 101 / 010"], "C",
       "Same image and map as ICT 2021 Q19, but the options are in a different order: the plus-shaped filter 010 / 111 / 010 is option C here.", 5),
    NUM("Perceptron: inputs 3 and 2 with weights 2 and −1; y = 0 if z &lt; 5, 1 if z ≥ 5. What is y?",
        "z = 3 × 2 + 2 × (−1) = 6 − 2 = 4. Since 4 &lt; 5, <b>y = 0</b>. (Note the threshold is 5, not 0.)", 6),
    MC("Sequence of nodes visited by Breadth-First Search on the binary tree 1–15?",
       ["1,2,3,4,5,6,7,8,9,10,11,12,13,14,15", "1,2,4,5,8,9,10,11,12,3,6,7,13,14,15", "1,2,4,8,9,3,6,12,13,5,10,7,14,11,15", "1,2,4,8,9,5,10,11,3,6,12,13,7,14,15"], "A",
       "Level by level. Option D is the depth-first order.", 3, fig=num_tree()),
    MC("Which string is <b>not</b> accepted by the FSM? (Same machine as ICT 2021 Q17.)",
       ["ababacdaac", "aaaacdaab", "aacdbdb", "ababacdbdb"], "B",
       "aaaacdaab ends … S4 –d→ S3 –a→ S1 –a→ S2 –b→ S1, which isn't accepting. The other three end in S4.", 3, fig=FSM1),
    MC("Which task-environment description best characterises playing a game of tennis?",
       ["Fully observable, stochastic, episodic (every point is separate), dynamic, continuous, multi-agent.",
        "Partially observable, stochastic, sequential, dynamic, continuous, single agent",
        "Partially observable, stochastic, sequential, dynamic, continuous, multi-agent.",
        "Partially observable, deterministic, sequential, static, discrete, single agent."], "A",
       "The 2021 key uses the textbook's classification: fully observable, stochastic, episodic, dynamic, continuous, multi-agent.", 3,
       key="Arguable (C is defensible), but the module's key consistently picks this one."),
    TF("Voice assistants such as Siri and Cortana are now good at coping with embedded sentences.", False, "Keyed False in the 2021 paper.", 1),
    TF("A typical automatic feature extraction and classification system consists of an input layer, convolution and pooling layers, and finally a fully connected output layer.", True, "A CNN.", 1),
    TF("A perceptron can model any logical function.", False, "Not XOR.", 1),
    TF("A rational agent chooses whichever action maximizes the expected value of the performance measure given the percept sequence to date.", True, "The lecture's definition.", 1),
    MC("Start state 1; each state k has successors 4k, 4k + 1, 4k + 2 (1 → 4, 5, 6; 4 → 16, 17, 18). Order of nodes visited by <b>breadth-first</b> search to a depth of 2?",
       ["1,4,16,5,20,6,24,17,18,21,22,25,26", "1,4,16,17,18,5,20,21,22,6,24,25,26", "1,4,5,6,16,20,24,17,21,25,18,22,26", "1,4,5,6,16,17,18,20,21,22,24,25,26"], "D",
       "Depth 1: 4, 5, 6. Depth 2, in order: children of 4 (16, 17, 18), of 5 (20, 21, 22), of 6 (24, 25, 26). Option B is the depth-first order. (Option A is partly illegible in the scan.)", 7),
  ])]))

PAPERS.append(dict(
  slug="mock-ict-2", title="Mock ICT 2 (2025, with key)",
  pdf="exam-prep/past-papers/Mock-ICT-2-2025-with-key.pdf",
  intro="Screenshots of the 2025 Blackboard mock in two parts (weeks 1–6, then weeks 7–10), with the official “Correct answer” marked. All the keyed answers here were checked and agree with independent working (one duplicated question is omitted).",
  sections=[("Part 1: Weeks 1–6", [
    TF("The Turing Test is a method of inquiry in AI for determining whether a computer is capable of thinking like a human being.", True, "Turing's 1950 imitation game (week 1).", key=None),
    TF("Ethical issues related to AI include privacy concerns and the impact on job markets.", True, "Both are on the lecture's list of concerns (weeks 1, 4, 10)."),
    TF("If Spouse(x, z) means “x is the spouse of z”, then ∃x ∀x, y, z Spouse(x, z) ∧ Spouse(y, z) ⇒ x = y means “Everyone can be the spouse of any given person.”", False,
       "It says spouses are unique (monogamy)."),
    TF("Move ordering has no effect on Alpha-Beta pruning.", False, "Ordering changes how much is pruned, not the result."),
    TF("The minimax algorithm is only applicable to two-player, zero-sum games.", True,
       "Keyed True: minimax as taught (MAX vs MIN backing up one value) assumes two players with opposite interests.",
       key="Strictly, minimax can be generalised to more players (with a vector of utilities, as in Russell &amp; Norvig), but answer as the module teaches it: True."),
    MC("Which is <b>not</b> a primary characteristic of an intelligent agent?",
       ["Reactivity", "Ability to play board games", "Proactiveness", "Autonomy"], "B",
       "The lecture lists autonomy, reactivity, proactiveness and social ability. Playing board games is an application, not a characteristic."),
    MC("What is the CNF of (P ⇒ P) ⇔ Q?",
       ["(P ∨ ¬P ∨ ¬Q) ∧ (¬P ∨ Q) ∧ (P ∨ Q)", "(¬P ∨ ¬Q) ∧ (¬P ∨ Q) ∧ (P ∨ Q)", "(P ∧ ¬Q) ∨ (¬P ∧ Q) ∨ (P ∧ Q)", "(P ∧ ¬P) ∨ (¬Q ∧ ¬P) ∨ (Q ∧ P)"], "A",
       "Same as ICT 2021 Q10: eliminate ⇔ and ⇒, apply De Morgan, distribute."),
    MC("The CNF (clausal) form of A ⇒ (B ∧ C) is:",
       ["(A ∨ B) ∧ (¬A ∨ C)", "(¬A ∨ ¬B) ∧ (A ∨ C)", "(A ∨ ¬B) ∧ (A ∨ ¬C)", "(¬A ∨ B) ∧ (¬A ∨ C)"], "D",
       "A ⇒ (B ∧ C) ≡ ¬A ∨ (B ∧ C) ≡ (¬A ∨ B) ∧ (¬A ∨ C) (distribute ∨ over ∧)."),
    MC("In this minimax game tree, what is the value at the root?", ["100", "2", "12", "20"], "C",
       "MAX layer: 20, 2, 100, 12 → MIN layer: 2, 12 → root 12. Same tree as ICT 2021 Q8.", fig=tree_bin([20, 4, 2, 1, 100, 8, 6, 12])),
    MC("Which of the following is an informed search technique?",
       ["Breadth-first search", "Depth-first search", "Depth-limited search", "A* algorithm"], "D",
       "A* uses a heuristic h(n), which is what “informed” means. The others use only the problem definition."),
    MC("KB rules: 1. P ⇒ Q, 2. L ∧ M ⇒ P, 3. B ∧ L ⇒ M, 4. A ∧ B ⇒ L, 5. A, 6. B. Testing query Q by <b>backward chaining</b>, in what sequence are the rules used?",
       ["5, 6, 4, 2, 3, 1", "1, 2, 4, 5, 6, 3"], "B",
       "Goal-driven: Q needs P (rule 1); P needs L and M (rule 2); L needs A and B (rule 4) → facts 5, 6; then M needs B and L (rule 3), both already known. Option A is the forward-chaining (data-driven) order.",
       key="Only two of the options are visible in the screenshot."),
    MC("Sequence of nodes visited during <b>Depth</b>-First Search on the tree 1–15?",
       ["1,2,3,4,5,6,7,8,9,10,11,12,13,14,15", "1,2,4,8,9,5,10,11,3,6,12,13,7,14,15", "1,2,4,9,8,5,11,10,3,6,13,12,7,15,14", "1,3,6,12,13,7,14,15,2,4,8,9,5,10,11"], "B",
       "Go left as deep as possible, then backtrack: 1, 2, 4, 8, 9, 5, 10, 11, 3, 6, 12, 13, 7, 14, 15.", fig=num_tree()),
    MC("With alpha-beta pruning on this tree (A MAX; B, C MIN; D, E, F, G MAX; leaves 2 3 | 5 9 | 0 1 | 7 5), which gives the α and β values at node E?",
       ["2, 5", "3, 5", "5, 3", "3, 9"], "C",
       "D = max(2, 3) = 3, so at B, β = 3. E inherits β = 3; its first leaf 5 raises α to 5. Now α (5) ≥ β (3), so E's second leaf (9) is pruned. At E: α = 5, β = 3.",
       fig=tree_bin([2, 3, 5, 9, 0, 1, 7, 5], letters="ABCDEFG")),
    NUM("A* from <b>Craiova</b> to Bucharest with the straight-line heuristic: what is f(Pitesti)?",
        "Craiova → Pitesti is 138 km, h(Pitesti) = 98, so f = g + h = 138 + 98 = <b>236</b>. " + ROMANIA),
  ]), ("Part 2: Weeks 7–10", [
    TF("Learning in Neural Networks happens through the adjustment of weights.", True, "Gradient descent and backprop update the weights."),
    TF("In computer vision implementations, classification is more difficult than segmentation.", False, "Segmentation (per-pixel labels) is hardest."),
    TF("ChatGPT uses LSTM models.", False, "It's built on the Transformer (self-attention), not recurrent LSTMs (week 10)."),
    TF("Generative AI models learn the patterns and structure of their input training data and then generate new data that has similar characteristics.", True, "The lecture's definition of GenAI."),
    MC("Identify the type of learning in which only labelled training data is used.",
       ["Unsupervised learning", "Reinforcement learning", "Semi-supervised learning", "Supervised learning"], "D",
       "Labels for every example = supervised. Semi-supervised mixes labelled and unlabelled data."),
    MC("A neural network must classify samples into 5 groups; each sample is 3 values. How would you design it?",
       ["Input layer with 3 inputs, output layer with 5 outputs, and hidden layers", "Input layer with 5 inputs, output layer with 3 outputs, and hidden layers", "Input layer with 2 inputs, output layer with 2 outputs, and hidden layers"], "A",
       "Inputs = number of features (3); outputs = number of classes (5, with softmax)."),
    MC("Select the primary purpose of large language models (LLMs).",
       ["To create a new language", "To process and understand vast amounts of natural language data", "To translate languages in real time", "To summarise text"], "B",
       "Translation and summarisation are applications; the core purpose is modelling (and generating) natural language."),
    MC("You have a balanced dataset with 1,000 samples. Which data split strategy is correct?",
       ["50% train, 50% test", "95% train, 5% test", "80% train, 10% validation, 10% test", "20% train, 10% validation, 70% test"], "C",
       "Most data for training, plus held-out validation (tuning) and test (final check). Week 8 suggests 80/10/10 for larger datasets, 60/20/20 for small ones."),
    MC("Input volume 32 × 32 × 3. Apply 10 filters of 5 × 5 with stride 1 and padding 2. Output volume?",
       ["36 × 36 × 10", "34 × 34 × 10", "32 × 32 × 10", "30 × 30 × 10"], "C",
       "(32 − 5 + 2 × 2)/1 + 1 = 32, so 32 × 32, and depth = number of filters = 10."),
    MC("For that layer, how many parameters?", ["760", "750", "1024"], "A",
       "Each filter: 5 × 5 × 3 = 75 weights + 1 bias = 76. × 10 filters = <b>760</b>. (750 forgets the biases.)"),
    MC("What is the primary purpose of convolutional layers in a CNN?",
       ["To reduce dimensionality using pooling", "To extract spatial features such as edges, textures and patterns", "To connect every neuron to every neuron in the adjacent layer", "To classify input data into predefined categories"], "B",
       "Reducing size is pooling's job, full connection is a dense layer's, and classification happens at the output."),
    MC("What is the primary function of the ReLU activation function?",
       ["To update the weights during backpropagation", "To initialise the weights", "To calculate the loss", "To introduce non-linearity and help the model learn complex patterns"], "D",
       "ReLU = max(0, x), applied element-wise; without non-linearity, stacked layers collapse into one linear map."),
    MC("What is a key characteristic of an LLM?",
       ["It operates only on structured data such as tables and graphs", "It requires manual feature engineering for every task", "It uses billions of parameters to understand and generate human-like text", "It is trained only on domain-specific datasets"], "C",
       "Huge pretrained Transformer; no hand-made features; broad training data."),
    MC("Which technique is commonly used to fine-tune an LLM for a specific task?",
       ["Convolutional layers for feature extraction", "Hard-coding rules", "Decision trees to interpret outputs", "Transfer learning with task-specific data"], "D",
       "Fine-tuning = continue training the pretrained base model on task data (week 10; the GPT-2 → IMDB notebook)."),
    MC("Which loss function is most common for multi-class classification?",
       ["Categorical cross-entropy", "Mean squared error", "Mean absolute error", "Cosine similarity"], "A",
       "Softmax output + cross-entropy; MSE/MAE are for regression (week 8)."),
  ])]))

PAPERS.append(dict(
  slug="ict-2025-questions", title="ICT 2025 question set (a student's graded attempt)",
  pdf="exam-prep/past-papers/ICT-2025-questions-graded-student-attempt.pdf",
  intro="Screenshots of a previous student's <b>graded attempt</b> at a 2025 Blackboard test: the ticked options are <i>their</i> answers, with the marks they got. This is <b>not an answer key</b>. The answers below were worked out independently. Where the student lost marks, the note says what went wrong (useful: these are the common traps). Questions 21–24 have no number in the scan and some options are cut off.",
  sections=[("Questions", [
    MC("In FOL syntax, which symbols define an atomic sentence of the form P(t₁, …, tₙ)?",
       ["Connectives and constants", "Functions and equality", "Equality and quantifiers", "Variables and quantifiers", "Predicates and terms"], "E",
       "Atomic sentence = predicate(term₁, …, termₙ) (or term = term). Terms are constants, variables or functions (week 5).",
       key="The student chose D; quantifiers build <i>complex</i> sentences, not atomic ones."),
    TF("The agent function maps the agent's percepts (P) directly to actions (A), disregarding the history of percepts.", False,
       "The agent function maps the whole percept <b>history</b>: f : P* → A. (Ignoring history is what a simple <i>reflex</i> agent does.)"),
    NUM("A* from <b>Mehadia</b> to Bucharest (straight-line heuristic). What is f(Pitesti)?",
        "The cheapest route to Pitesti is Mehadia → Dobreta (75) → Craiova (120) → Pitesti (138): g = 333, h = 98, so f = <b>431</b>. (Verified by computation; the full optimal path continues to Bucharest for 434 km.) " + ROMANIA,
        key="The student answered 714 and scored 0/6. Use the cheapest g to the node plus h. Don't add up the whole map.",
        hint="g(Pitesti) is the cheapest road distance from Mehadia to Pitesti. Which way round is shorter?"),
    TF("Variational auto-encoders (VAE) are generative models composed of an encoder that maps input to a latent space and a decoder that generates the output or new data.", True, "Week 10's description of VAEs."),
    MC("Which branches will alpha-beta prune? Leaves: 50 25 100 | 30 15 60 | 5 10 40.",
       ["A22, A23, A32, A33", "A22, A23", "A2, A3", "A12, A13, A23", "A23, A32, A33"], "E",
       "MIN₁ = 25 → α = 25. MIN₂: 30 &gt; 25 keep going; 15 ≤ 25, so prune A23. MIN₃: 5 ≤ 25, so prune A32, A33.", fig=tree_3x3([50, 25, 100, 30, 15, 60, 5, 10, 40])),
    NUM("Root value of this tree (MAX at top, MIN below, then MAX, then leaves 7 2 | 9 3 | 8 1 | 6 5)?",
        "MAX layer: 7, 9, 8, 6 → MIN layer: min(7, 9) = 7, min(8, 6) = 6 → root max(7, 6) = <b>7</b>.", fig=tree_bin([7, 2, 9, 3, 8, 1, 6, 5])),
    NUM("100 samples: 95 class A, 5 class B. A classifier predicts A for everything. Accuracy (two decimal places)?",
        "95/100 = <b>0.95</b>. It looks good but catches none of class B: the accuracy paradox (weeks 7–8).",
        key="The student typed “95” and scored 0: the question asked for a decimal. Read the requested format."),
    MC("Which ethical concern is specifically highlighted regarding the societal implications of agent decisions?",
       ["Lack of computational power", "Transparency and explainability of agent decisions", "Poor performance measures", "Limited scope for single-agent systems", "Inability to handle large datasets"], "B",
       "On the week-4 lecture's ethics slide (with bias, privacy, accountability, workforce)."),
    TF("ReLU is a non-linear activation function that replaces all negative values in the convolution output with zero.", True, "max(0, x) (week 9)."),
    MC("During inference (e.g. translation), how does a Transformer-based LLM produce the full output sequence?",
       ["Randomly selecting words until a grammatical sentence forms", "Selecting the entire sequence by the highest accumulated probability", "Outputting one word at a time, feeding it back in to determine the next word, until an end-of-sequence token", "Using only the encoder output to calculate the full target sequence", "Generating all words simultaneously in the output layer"], "C",
       "Autoregressive generation: one token at a time, fed back in (week 10's “Soy → un → estudiante”).",
       key="The student chose E and scored 0/4."),
    TF("The existential quantifier (∃) is roughly equivalent to the conjunction (∧) of instantiations of a sentence.", False,
       "∃ ≈ a <b>disjunction</b> (∨) of instances; ∀ ≈ a conjunction (week 5).", key="The student answered True and scored 0/2: the classic ∀/∃ mix-up."),
    TF("The validation set is used to fine-tune and validate the model, while the test set is used for the final evaluation of its performance.", True, "Train / validate (tune) / test (final)."),
    TF("ANNs are primarily useful because they can model non-linear and complex relationships between input and output data.", True, "Hidden layers + non-linear activations."),
    MC("Which subfield of AI is associated with Bayesian networks and Markov models?",
       ["Uncertainty and probabilistic models", "Robotics and perception", "Problem solving and search", "Knowledge representation and reasoning", "Reinforcement learning"], "A",
       "Straight from the week-1 field map.", key="The student chose E and scored 0/3."),
    TF("Uninformed search strategies include breadth-first search, uniform-cost search, and A* search.", False, "A* uses a heuristic, so it's <i>informed</i>."),
    MC("What primarily makes an exact minimax solution to chess infeasible?",
       ["Exponential number of game states and depth of the tree", "Lack of a terminal test", "Optimality", "Time limits", "Requirement for an evaluation function"], "A",
       "b ≈ 35, m ≈ 100 → about 35<sup>100</sup> positions (week 3)."),
    MC("Minimax achieves “perfect play” for which category of games?",
       ["Deterministic, perfect-information games", "Cooperative games", "Nondeterministic games like backgammon", "Imperfect-information games like poker", "Games with three or more players"], "A",
       "The lecture's wording. Chance needs expectiminimax."),
    TF("The key difference between games and standard search problems is that in games the solution must be a strategy specifying a move for every possible opponent reply.", True, "The opponent is unpredictable (week 3)."),
    MC("In y = mx + b + ε, what does y represent in linear regression?",
       ["The slope", "The initial random value", "The independent variable (input)", "The error term (residual)", "The dependent variable (output)"], "E",
       "y is the target / dependent variable; x is the independent variable."),
    MC("In k-means, after assigning all samples to the nearest centroid, what is the next step?",
       ["Calculate the Gini index", "Recalculate the centroids as the mean of each cluster's points", "Randomly select new initial centroids", "Stop and output the final model", "Generate a confusion matrix"], "B",
       "Assign → update → repeat until nothing changes."),
    MC("What is a valid stopping criterion when generating a decision tree?",
       ["When training and test data are merged", "When the model achieves 100% precision", "When the number of leaves equals the number of features", "When the Gini index reaches 0.5", "When all data in the node belongs to the same class"], "E",
       "A pure node (Gini 0) can't be split usefully. Max depth and minimum samples are the other usual limits (week 7).",
       key="The student chose C."),
    MC("The Gini index is an attribute selection measure used in decision trees to quantify what?",
       ["The likelihood of misclassifying a randomly chosen sample (impurity)", "The speed of model convergence", "The complexity of the dataset"], "A",
       "Gini = 1 − Σ pₖ² (only three options are visible in the scan)."),
    TF("Adversarial search is a technique commonly applied to pathfinding and optimisation problems.", False,
       "Adversarial search is for games against an opponent; path-finding uses (informed) search such as A*.", key="The student answered True and scored 0/1."),
    MC("Which filter, convolved with the image (stride 1, no padding), gives the feature map? Image: 01000 / 10001 / 00001 / 01110 / 10111. Feature map: 211 / 322 / 245.",
       ["111 / 101 / 101", "111 / 110 / 011"], "B",
       "Checked by computation: filter B gives [2 1 1 / 3 2 2 / 2 4 5] exactly; A gives [2 1 2 / 2 2 3 / 3 3 4]. (Only options A and B are visible in the scan.)"),
    MC("How does Iterative Deepening Search proceed?",
       ["Switching between BFS and DFS", "Strictly following the lowest path cost g(n)", "Maintaining a closed set", "Expanding the node closest to the goal by h(n)", "Running depth-limited search with limits 0, 1, 2, … ∞"], "E",
       "IDS = repeated DLS with growing limits (week 2)."),
    NUM("A conv layer uses 6 filters of size 2 × 2. Ignoring biases, how many weights?",
        "6 × (2 × 2) = <b>24</b> (assuming a single input channel; with C channels it would be 6 × 2 × 2 × C)."),
    NUM("Perceptron: inputs 5, 8, 1 with weights 3, −2, 4; y = 0 if u &lt; 0, 1 if u ≥ 0. What is y?",
        "u = 15 − 16 + 4 = 3 ≥ 0, so <b>y = 1</b>."),
    MC("CNF of T ∨ ¬((P ∧ Q) ⇒ R)?",
       ["(T ∨ P) ∨ (Q ∧ ¬R)", "(T ∨ P) ∧ (T ∨ (Q ∧ ¬R))", "(T ∨ P ∨ Q) ∧ (T ∨ ¬R)", "(T ∨ P) ∧ (T ∨ Q) ∧ (T ∨ ¬R)"], "D",
       "¬((P ∧ Q) ⇒ R) ≡ ¬(¬(P ∧ Q) ∨ R) ≡ P ∧ Q ∧ ¬R. Then T ∨ (P ∧ Q ∧ ¬R) distributes to (T ∨ P) ∧ (T ∨ Q) ∧ (T ∨ ¬R). B isn't fully in CNF: it still contains a ∧ inside a clause.",
       key="The student chose B and scored 0/7: always finish distributing until every clause is a plain OR of literals."),
    MC("Graph: S → A = 3, S → B = 4, A → G = 6, B → G = 2. Which set of h-values is admissible?",
       ["h(S) = 5, h(A) = 7, h(B) = 1", "h(S) = 5, h(A) = 5, h(B) = 3", "h(S) = 7, h(A) = 5, h(B) = 1", "h(S) = 6, h(A) = 6, h(B) = 2"], "D",
       "True costs: h*(A) = 6, h*(B) = 2, h*(S) = min(3 + 6, 4 + 2) = 6. D never exceeds them. A overestimates A (7 &gt; 6), B overestimates B (3 &gt; 2), C overestimates S (7 &gt; 6)."),
    TF("The discriminator network in a GAN is trained until it can no longer distinguish between fake and real data.", True,
       "The lecture's wording: training continues until the discriminator can't tell fakes from real data (the generator has “won”)."),
  ])]))

# ---------------------------------------------------------------- render
HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<link rel="stylesheet" href="../assets/style.css">
<script src="../assets/app.js"></script>
</head>
<body data-section="exam" data-store="{store}">
<!-- GENERATED by scripts/build-exam-prep.py; edit that file, not this one. -->
<main class="content">
"""
FOOT = "</main>\n</body>\n</html>\n"

def render_q(q, n, pid):
    pts = f'<span class="pts">{q["pts"]} pt{"s" if q["pts"] != 1 else ""}</span>' if q.get("pts") else ""
    h = f'<article class="qa" id="{pid}-q{n}">\n  <h3>Q{n}{pts}</h3>\n  <p>{q["text"]}</p>\n'
    if q.get("fig"): h += f'  <div class="fig">{q["fig"]}</div>\n'
    if q.get("hint"): h += f'  <div class="qa-hint">{q["hint"]}</div>\n'
    if q.get("opts"):
        h += f'  <ol class="qa-opts" data-answer="{q["ans"]}">' + "".join(f"<li>{o}</li>" for o in q["opts"]) + "</ol>\n"
        ans = f'<p><b>Answer: {"ABCDEFG"[q["ans"]]}. {q["opts"][q["ans"]]}</b></p>'
    else:
        ans = ""
    h += f'  <div class="qa-a">{ans}<p>{q["why"]}</p>'
    if q.get("key"): h += f'<div class="keynote">⚠️ {q["key"]}</div>'
    return h + "</div>\n</article>\n"

def page(p):
    out = HEAD.format(title=f"Exam prep · {p['title']}", store="exam-" + p["slug"])
    out += f'<p class="tag">Exam prep · past paper</p>\n<h1>{p["title"]}</h1>\n<p class="lede">{p["intro"]}</p>\n'
    out += f'<p class="small muted">Source: <code>{p["pdf"]}</code> (from upstream, see <code>UPSTREAM.md</code>). Multiple choice: pick an option to unlock the answer. Number questions: write your working first. Progress is saved in this browser.</p>\n<span class="qa-intro-end"></span>\n'
    n = 0
    for title, qs in p["sections"]:
        out += f"<h2>{title}</h2>\n"
        for q in qs:
            n += 1
            out += render_q(q, n, p["slug"])
    return out + FOOT, n

def index(counts):
    cards = "".join(
        f'<div class="card"><div class="wk">{c} questions</div><h3>{p["title"]}</h3><p>{p["intro"].split(". ")[0]}.</p>'
        f'<div class="prog" data-store="exam-{p["slug"]}"></div><div class="links"><a href="{p["slug"]}.html">✍️ Practise</a></div></div>'
        for p, c in zip(PAPERS, counts))
    return HEAD.format(title="Exam prep · Applied AI in-class test", store="exam-index") + f"""<p class="tag">Exam prep</p>
<h1>In-class test preparation</h1>
<p class="lede">Past papers and mocks from earlier cohorts as interactive Q&amp;A, with every answer worked out and checked, and every place the original keys go wrong flagged.</p>
<h2 id="format">What the test looks like</h2>
<ul>
  <li><b>This year</b> (Lecture 1): in-class test worth <b>50%</b>, in <b>week 12</b> in your seminar, on Blackboard, <b>90 minutes</b>, multiple choice and short answer, covering everything up to week 11. You must attend in person (or have mitigating circumstances).</li>
  <li><b>Format of past tests</b>: the 2022 mock says the full test had “10 T/F questions, and 20 multiple choice and enter a value questions”. The 2021 paper had 10 T/F plus 20 MC (100 points). Calculations (A*, minimax, alpha-beta, CNF, perceptrons, convolution, pooling, conv output sizes/parameters) carry the most marks per question.</li>
</ul>
<div class="callout warn"><b>Before you trust any key</b><p>The 2021 paper's printed key has 3 wrong answers and 1 flawed question; the “ICT 2025 questions” file is a student's graded attempt, not a key. Every answer on these pages was re-derived (search, game trees, logic and convolutions were checked by code). Older papers also include topics that aren't in this year's lectures: <b>probability</b> (Bayes' rule, joint distributions, independence) and <b>finite-state machines</b>. Ask your tutor whether they're still examined.</p></div>
<h2 id="papers">Papers</h2>
<div class="cards">{cards}</div>
<h2 id="most-tested">Most-tested skills (across all four papers)</h2>
<div class="tablewrap"><table>
<tr><th>Skill</th><th>Where to practise</th></tr>
<tr><td>A* f = g + h on the Romania map; admissible heuristics</td><td><a href="../week-02/explained.html#heuristics">Week 2 map widget</a> · <a href="../week-03/tutorial.html">search tutorial</a></td></tr>
<tr><td>BFS / DFS visiting order; complexity</td><td><a href="../week-02/explained.html#tree-search">Week 2 tree stepper</a></td></tr>
<tr><td>Minimax values; which branches alpha-beta prunes; α/β at a node</td><td><a href="../week-03/explained.html#alphabeta">Week 3 alpha-beta stepper</a></td></tr>
<tr><td>CNF conversion; resolution; chaining order</td><td><a href="../week-05/explained.html#cnf">Week 5 converter and prover</a></td></tr>
<tr><td>Perceptron outputs; which bias/weights give AND/OR</td><td><a href="../week-08/explained.html#perceptron">Week 8 perceptron</a></td></tr>
<tr><td>Convolution, pooling, output size and parameter counts</td><td><a href="../week-09/explained.html#conv">Week 9 widgets</a></td></tr>
<tr><td>Definitions T/F: agents, rationality, ML types, metrics, LLMs, GANs/VAEs</td><td>Each week's recap boxes and tutorial Q&amp;A</td></tr>
</table></div>
<h2 id="notes">Other material</h2>
<p><code>exam-prep/student-notes/</code> holds a previous student's revision notes (AI-assisted summaries). They're handy as a second explanation but not authoritative: one says pooling “prevents overfitting by reducing parameter count” (pooling has no parameters; it shrinks what later layers receive). This year's lectures, the explainers and the tutorial Q&amp;A pages are the standard.</p>
<script>
AAI.ready(function () {{
  AAI.$$(".prog[data-store]").forEach(function (el) {{
    var p = null; try {{ p = JSON.parse(AAI.store("aai-progress-" + el.getAttribute("data-store")) || "null"); }} catch (e) {{}}
    el.textContent = p ? (p.revealed + "/" + p.total + " answered · " + p.got + " got it") : "Not started";
  }});
}});
</script>
""" + FOOT

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    counts = []
    for p in PAPERS:
        text, n = page(p)
        (OUT / f"{p['slug']}.html").write_text(text, encoding="utf-8")
        counts.append(n)
        print(f"{p['slug']}.html: {n} questions")
    (OUT / "index.html").write_text(index(counts), encoding="utf-8")
    print("index.html")

if __name__ == "__main__":
    main()
