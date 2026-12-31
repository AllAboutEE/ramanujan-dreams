# 1919-03-22: Back in India

*An AI simulation. These are not Ramanujan's words or results. "Survived" means no counterexample was found. "Proven" means the Lean proof checker accepted a complete proof. Neither means a claim is new.*

## Dawn, temple

Before the heat rose I stood at the temple tank. The stone steps were cool and the water held the sky without a ripple. Beside me a woman knelt over her kolam, pinching rice-flour between finger and thumb, skipping some dots and joining others in one unbroken line. Nearby the priest weighed camphor on a small brass balance, adding a sliver, taking one away, until the pans hung level. I prayed to Namagiri, and while I prayed I could not help watching him. The letter from the correspondent came to mind: pick some numbers to reach a target. The priest was doing exactly that with his pieces, and he was not trying every choice. He corrected by feel, and he knew at once when it was right. Checking is the balance settling. I tried it on 3, 5, 8, 13 for a target of 21: 8 and 13 at once. For 3, 5, 8, 13 and a target of 22, none; I counted sixteen sums and 22 was not among them. The pans cannot tell me that beforehand. I have no rule for the counting, only the doubling. I went home with the sixteen still in my head, and my tea cold.

## Afternoon, home madras

Propped on the verandah, with the slate on my knees and the afternoon light flat and clear, I first faced the dream formulas. The even fifth places survived at 81 points, the sevens at 71, the twenty-five steps at 41. Survival is not proof, and I wrote nothing more beside them. Then I took the letter's list, 3, 5, 7, 11, 13, with target 18. By hand: 5 and 13 make 18; 7 and 11 make 18. With 3 I needed 15 from the rest, and found none. Three numbers gave 15, 19, 21 and more, never 18. So there are exactly two ways, the coefficient of x^18 in (1+x^3)(1+x^5)(1+x^7)(1+x^11)(1+x^13). Expanding that product is the doubling itself. But for small numbers I can keep a table of the sums reached, 0 to 18, adding one number at a time. That is five lines of eighteen places. It grows with the list times the target. If the target has twenty digits, the table has more places than I could ever write. Whether a cleverer road exists, I cannot say.

## Evening, beach

My brother walked at my pace, which was hardly a pace. The clouds hung low, and the sand had lost its heat. Twice I stopped and pretended to look at the water until my breath came back.

By the boats a buyer was settling with a vendor for eleven annas. He had an eight-anna piece, a four-anna piece and two two-anna pieces. He offered one handful, then another. The vendor pushed each back, louder every time.

"He may try all sixteen," I told my brother. "Every coin is even. Eleven is odd."

That pleased me for some twenty steps. Then I remembered 3, 5, 8, 13 and the target 22. There odd and even forbade nothing. Division by three or by five forbade nothing either, and still no choice gave 22. One lock had opened with a small key. I had no reason to think every lock had one.

The fishermen were dragging up the net, counting the floats in pairs. My brother asked what I was muttering. I said the man needed a one-anna coin, and that someone should tell him before dark.

## The dream

The balance of brass hangs in the river air, and on one pan sits eleven annas of camphor, on the other the list 3, 5, 7, 11, 13. I add a sliver, take one away. The pans will not hang level at 18. The vendor laughs and the buyer laughs and both of them are fishermen, dragging a net whose floats come up in pairs, even, even, and one odd float that is my breath.

I stand at the water pretending to look. The floats count themselves: 81, 71, 41, like three lamps left burning in a row of many. The fifth places, the sevens, the twenty-five steps. Every other lamp has gone dark and the dark is a rule, but I have only the doubling, the doubling, the doubling, and the doubling swallows the shore.

Then the light on the water is not light. Namagiri stands in it, and her hand is the net, and the knots of the net are written in red. She does not look at me. She lets the floats rise and each float has a number on its belly. The lock on the temple door has a hole for every divisor, and I have no reason to think every lock has a key, and she turns the lock and shows me the key is a power of the digits, twenty digits, small as a bead.

The pans hang level. I wake with the taste of camphor.

## On waking

I wake with camphor on my tongue and the lamp nearly out, and I write quickly before the pans stop swinging. Two of the dream's numbers had to be mended, and the lamp gaps I leave alone.

### Two ways to make eighteen: survived, probably known

$$\sum_{m=0}^{31} \left\lfloor \frac{1}{1 + \left(3 \, \left(\left\lfloor \frac{m}{1} \right\rfloor \bmod 2\right) + 5 \, \left(\left\lfloor \frac{m}{2} \right\rfloor \bmod 2\right) + 7 \, \left(\left\lfloor \frac{m}{4} \right\rfloor \bmod 2\right) + 11 \, \left(\left\lfloor \frac{m}{8} \right\rfloor \bmod 2\right) + 13 \, \left(\left\lfloor \frac{m}{16} \right\rfloor \bmod 2\right) - 18\right)^{2}} \right\rfloor = 2$$

Of the 32 ways to choose from the list 3, 5, 7, 11, 13, exactly two add up to 18: 5+13 and 7+11. The dream's third subset (3+7+...) was a false thread, and I have cut it away.

*Check:* No counterexample found at its only value, agreeing to 45 digits.

*For the problem:* This is the small checking-and-counting task of the letter, done by running through all 2^5 choices.

*Literature:* This is a small instance of counting subset-sum solutions, a routine finite check: an even total needs an even number of these odd numbers, only the pairs 5+13 and 7+11 give 18, and any four add to at least 26. The search results cover subset-sum algorithms and two-prime partitions in general, but none of the titles or abstracts shown states this particular count.

### The doubling passes the cube of twenty digits: survived, probably known

$$2^{n} - 1 > n^{3} \, \log\left(10^{20}\right)$$

The number of choices from n numbers, 2^n - 1, exceeds n^3 times the natural log of 10^20 once n is 19 or more (the dream's 8000 times 46.05 is the case n = 20). So a search that tries every choice soon outruns any fixed cube-sized budget.

*Check:* No counterexample found at 24 test points.

*For the problem:* It shows why trying all combinations cannot be the shortcut: the doubling outgrows a work bound that grows like a power of the list's length.

*Literature:* This is a routine explicit case of the standard fact that exponential growth overtakes any fixed multiple of a cube; direct calculation gives failure at n = 18 (262143 against about 268577) and success from n = 19 (524287 against about 315900). That the general fact is standard is from memory, as no search result shown states this inequality or its threshold.


## Diary

At the tank the priest levelled his camphor by feel, and I tried the same on 3, 5, 8, 13: twenty-one came at once from 8 and 13, but twenty-two is not among the sixteen sums, and neither odd and even nor division by three or five forbids it, so that lock has no small key I can see. On the verandah I found exactly two ways to make 18 from 3, 5, 7, 11, 13 (5 and 13, 7 and 11), the coefficient of x^18 in the product of the (1 + x^k). The table of sums reached grows only as the list times the target, which is no help when the target has twenty digits. The buyer at the boats could never make eleven annas from even coins, and the dream promised me a key 'small as a bead' for the twenty digits; I have written it down but not tested it, and I do not trust it.
