"""Executable examples for the loop-control demonstration and guided DevTools lab."""
from .models import Scene


def extend_loop_lesson(scenes):
    def demonstration(title, script, output, explanation, role="explain"):
        return Scene("teaching", title, narration=explanation, teaching_role=role, source_excerpt="loop control",
                     visual={"type":"demo", "panels":[script,output], "panel_headings":["JavaScript","Console output"]})

    modules = [
        demonstration("Compare two implementations",
            'const queue = ["A", "B", "C"];\nconsole.log(queue[0]);\nconsole.log(queue[1]);',
            "A\nB\nMissing ticket: C",
            "Imagine the queue yesterday had just two tickets. Two print statements appeared to solve the job. Today the third ticket is present in the array, yet the console shows only two lines. The data changed while the number of instructions stayed fixed. Adding one more statement would pass today's test, but it would fail again tomorrow. Instead, let the collection determine how many times one instruction runs. This gives us a specific success condition: every input ticket should produce exactly one output line."),
        demonstration("Separate a position from its value",
            'const q = ["A", "B"];\nfor (let i = 0; i < q.length; i++) {\n  console.log(i, q[i]);\n}',
            "0 A\n1 B",
            "Read the two columns separately. The first shows a position; the second shows the value at that position. Counting starts at zero, so the position of B is one. The limit is two because there are two tickets. When the counter reaches two, the test fails before the body runs. That is why there is no row labelled two. A counted loop earns its extra bookkeeping when the position matters. If all you need is the ticket itself, the collection loop expresses that intention more directly."),
        demonstration("Test the stopping boundary",
            'const q = ["A", "B"];\nfor (let i = 0; i <= q.length; i++) {\n  console.log(q[i]);\n}',
            "A\nB\nundefined",
            "Compare this header with the previous one. Only the comparison changed. At first the output looks convincing because the first two lines are right. Now inspect the third line. A length of two counts the items; it does not identify a third position. Allowing equality sends the program one step past the collection. Predict the same test on an empty array. Zero is already equal to its length, so the faulty loop tries to print once. The empty case exposes the boundary error even faster than the ordinary case."),
        demonstration("Trace a condition before printing",
            'let remaining = 2;\nwhile (remaining > 0) {\n  console.log(remaining);\n  remaining -= 1;\n}',
            "2\n1",
            "Now the question at the top concerns the remaining work. Start at two, check the condition, print two, and subtract one. At the next check the value is one, so the body runs a second time. On the next check the value is zero. The condition is false, so zero never appears in the output. Predict what happens if the starting value is zero. The very first check fails. Use this kind of loop when the decision to keep working depends on a condition you can test and update."),
    ]
    guided = [
        demonstration("Skip a ticket and keep visiting",
            'const q = ["A", "-", "C"];\nfor (const item of q) {\n  if (item === "-") continue;\n  console.log(item);\n}',
            "A\nC",
            "For guided practice, imagine the dash marks an empty ticket. The queue still has three entries. Follow the active value and predict each line before reading the result. On the dash, continue skips the rest of this pass. The next ticket is still visited, which is why C appears. Change the dash to B on your own copy. Without changing the loop header you should now see three printed tickets. Keep the two outputs so you can explain the difference between visiting an entry and printing it.", "guided_practice"),
        demonstration("Stop at a closing marker",
            'const q = ["A", "-", "C"];\nfor (const item of q) {\n  if (item === "-") break;\n  console.log(item);\n}',
            "A",
            "Change the requirement. This time the marker means the queue is closed. A later ticket should never be processed. Replace continue with break and trace the same input again. Both versions omit the marker. The difference becomes visible only if you place a real ticket after it. With break, the entire loop ends at the marker, so C disappears too. Move the marker to the first position and predict the result. This is a useful test because it separates an early exit from skipping a single unwanted value.", "guided_practice"),
    ]
    debug = demonstration("Inspect the first unexpected pass",
        'const q = ["A", "B"];\nfor (let i = 0; i <= q.length; i++) {\n  console.log(q[i]); // breakpoint\n}',
        "Watch expressions\ni: 2\nq.length: 2\nq[i]: undefined",
        "Open the browser's developer tools and put a breakpoint on the print statement. Add the counter, the queue length and the indexed value to your watch list. Step through until the value first becomes undefined. The queue still contains both tickets, so missing data is a poor explanation. The counter now equals the length. Change the upper bound to a strict comparison, remove the breakpoint, and run the original input again. Run the empty queue as a second test. A repair is convincing when it explains both the original symptom and this boundary case.", "misconception")
    position = next(i for i,s in enumerate(scenes) if s.teaching_role=="worked_example")
    scenes[position:position] = modules[:1]
    position = next(i for i,s in enumerate(scenes) if s.teaching_role=="guided_practice")
    scenes[position:position] = modules[1:]
    position = next(i for i,s in enumerate(scenes) if s.teaching_role=="misconception")
    scenes[position:position] = [*guided, debug]
