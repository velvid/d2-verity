# Preamble

This is script I made to help solve a puzzle for some friends for a video game called Destiny 2. The name of the zone containing the puzzle is _Verity_. This is just one component of the puzzle to speed up a tedious section that could be optimized with minimal communication.

The rules of the section could be summarized as follows:
- There are 3 rooms (with a player), each contaiing a statue which holds a unique shape.
    - A shape could be a square, triangle, or circle.
- In each room, there is a wall flashing with an "inventory" of shapes for that room.
    - In total, there are 6 shapes flashing among the walls, distributed to each room.
    - Initially, the shapes are randomly distributed to two shapes per room's wall.
- A player can give a shape from their wall to another player's wall.
- **The goal** is for each room's wall to flash between two unique shapes that are distinct from the shape held by the statue.
    - For example, if a room's statue holds a square, the walls must flash between a triangle and a circle.

One of the challenging parts of this puzzle is to coordinate which player must give shape to whom. Giving a shape is not trivial, and takes some in-game effort and time to do. This is why we'd like to achieve the final goal in the minimum amount of moves.

I found this puzzle interesting, since as I was devising an algorithm, I was imagining it as a directed graph of state transitions. And since the goal was to find the minimum path from two states, it sounded like the perfect application for breadth-first search. I never used a BFS algorithm in a practical setting outside of academia, so I was very eager to try it out.

# Usage

There is an interactive prompt when running the script.

The first input is to get the order of the shapes held by the statues. This can be any unique set of 3 letters to denote the shapes. I personally find XYZ easier to visualize.

```
$ python verity.py
Enter the order of unique items (i.e. XYZ)
>>> XYZ
```

The next input is to get the initial state of shapes flashing on the walls. This is a combination of two of each unique character from the prior input. We expect a triplet of pairs of characters.

```
Enter the starting items on the walls (i.e. XY YX ZZ)
>>> YY XX ZZ
```

The output from the prior input example will be as follows:

```
start: ('yy', 'xx', 'zz'), end: ('yz', 'xz', 'xy')
p1->p2: x ... ('yy', 'x', 'xzz')
p2->p0: z ... ('yyz', 'x', 'xz')
p2->p1: z ... ('yyz', 'xz', 'x')
p0->p2: y ... ('yz', 'xz', 'xy')
```

The final goal is deduced from the order of the statues from the first input.

```
p1->p2: x ... ('yy', 'x', 'xzz')
^             ^
|             |
|             the resultant state of the shapes on the walls after the action
|
player 1 gives shape 'x' to player 2
```