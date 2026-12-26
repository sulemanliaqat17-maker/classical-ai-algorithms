import math

class game:
    def __init__(self):
        self.b = [' ' for i in range(9)]

    def show(self):
        for r in [self.b[i * 3:(i + 1) * 3] for i in range(3)]:
            print('| ' + ' | '.join(r) + ' |')

    def moves(self):
        return [i for i, s in enumerate(self.b) if s == ' ']

    def set(self, p, l):
        self.b[p] = l

    def undo(self, p):
        self.b[p] = ' '

    def win(self):
        w = [
            [0, 1, 2], [3, 4, 5], [6, 7, 8],
            [0, 3, 6], [1, 4, 7], [2, 5, 8],
            [0, 4, 8], [2, 4, 6]
        ]
        for c in w:
            if self.b[c[0]] == self.b[c[1]] == self.b[c[2]] != ' ':
                return self.b[c[0]]
        if ' ' not in self.b:
            return 'Tie'
        return None


class agent:
    def __init__(self, s, os, maxp):
        self.s = s
        self.os = os
        self.maxp = maxp
        self.u = 0

    def best(self, g):
        print(f"\nAgent {self.s} computing optimal move...")
        sc, mv = self.mm(g, 0, -math.inf, math.inf, self.maxp)

        self.u = sc if self.maxp else -sc

        return mv, sc

    def mm(self, g, d, a, b, maxing):
        w = g.win()

        if w == self.s:
            return 10 - d, None
        elif w == self.os:
            return -10 + d, None
        elif w == 'Tie':
            return 0, None

        if maxing:
            me = -math.inf
            bm = None

            for m in g.moves():
                g.set(m, self.s)

                print(f"MAX ({self.s}) -> Depth {d}, Move {m}, Alpha: {a}, Beta: {b}")

                ev, _ = self.mm(g, d + 1, a, b, False)
                g.undo(m)

                if ev > me:
                    me = ev
                    bm = m

                a = max(a, ev)
                print(f"MAX Utility: {me}, Alpha: {a}")

                if b <= a:
                    print(f"*** CUTOFF at MAX *** Alpha: {a} >= Beta: {b}")
                    break

            return me, bm

        else:
            me = math.inf
            bm = None

            for m in g.moves():
                g.set(m, self.os)

                print(f"MIN ({self.os}) -> Depth {d}, Move {m}, Alpha: {a}, Beta: {b}")

                ev, _ = self.mm(g, d + 1, a, b, True)
                g.undo(m)

                if ev < me:
                    me = ev
                    bm = m

                b = min(b, ev)
                print(f"MIN Utility: {me}, Beta: {b}")

                if b <= a:
                    print(f"*** CUTOFF at MIN *** Alpha: {a} >= Beta: {b}")
                    break

            return me, bm


def main():
    g = game()

    ax = agent('X', 'O', True)
    ao = agent('O', 'X', True)  # each agent maximises its own score

    t = 'X'

    print("Initial Board State:")
    g.show()

    while g.win() is None:
        if t == 'X':
            mv, sc = ax.best(g)
            g.set(mv, 'X')

            print(f"\nX chose move {mv} with utility {sc}")
            print(f"Agent X Utility: {ax.u} | Agent O Utility: {ao.u}")

            t = 'O'
        else:
            mv, sc = ao.best(g)
            g.set(mv, 'O')

            print(f"\nO chose move {mv} with utility {sc}")
            print(f"Agent X Utility: {ax.u} | Agent O Utility: {ao.u}")

            t = 'X'

        g.show()

    r = g.win()

    print("\nSimulation Complete.")
    if r == 'Tie':
        print("Result: Game ended in a Tie.")
    else:
        print(f"Result: Agent {r} wins the game.")

if __name__ == '__main__':
    main()
