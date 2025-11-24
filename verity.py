import os
import pickle
import random
from dataclasses import dataclass
from copy import deepcopy
from collections import deque
from itertools import permutations


State = tuple[str, str, str]
UNIQUE_ITEMS = 'xyz'
INITIAL_STATE = tuple(2*item for item in UNIQUE_ITEMS)


@dataclass
class Action:
    """An action that can be performed on a state."""
    sender: int
    receiver: int
    item: str

    def __str__(self) -> str:
        return f'p{self.sender}->p{self.receiver}: {self.item}'

    def __hash__(self) -> int:
        return hash((self.sender, self.receiver, self.item))

    def __eq__(self, other) -> bool:
        return (self.sender, self.receiver, self.item) == \
            (other.sender, other.receiver, other.item)

    def __ne__(self, other) -> bool:
        return not self == other

    def __gt__(self, other) -> bool:
        return (self.sender, self.receiver, self.item) > \
            (other.sender, other.receiver, other.item)

    def __lt__(self, other) -> bool:
        return (self.sender, self.receiver, self.item) < \
            (other.sender, other.receiver, other.item)

    def __ge__(self, other) -> bool:
        return not self < other

    def __le__(self, other) -> bool:
        return not self > other


@dataclass
class Operation:
    """An operation that can be performed on a state."""
    action: Action
    resultant_state: State

    def __str__(self) -> str:
        return f'{self.action} ... {self.resultant_state}'

    def __hash__(self) -> int:
        return hash((self.action, self.resultant_state))

    def __eq__(self, other) -> bool:
        return (self.action, self.resultant_state) == \
            (other.action, other.resultant_state)

    def __ne__(self, other) -> bool:
        return not self == other

    def __gt__(self, other) -> bool:
        return (self.action, self.resultant_state) > \
            (other.action, other.resultant_state)

    def __lt__(self, other) -> bool:
        return (self.action, self.resultant_state) < \
            (other.action, other.resultant_state)

    def __ge__(self, other) -> bool:
        return not self < other

    def __le__(self, other) -> bool:
        return not self > other


StateGraph = dict[State, set[Operation]]


def create_state_from_items(items: str) -> State:
    """Creates a state fr3om a string of items."""
    if len(set(items)) != 3:
        raise ValueError('Invalid number of items')
    return tuple(2*item for item in items)


def sanitize_state(state: State) -> State:
    """Sanitizes a state by ensuring it's ordered and has no duplicates."""
    return tuple(''.join(sorted(items)) for items in state)


def get_all_initial_states() -> set[State]:
    """Generates all possible initial states."""
    states: set[State] = set()
    for perm in permutations(2*UNIQUE_ITEMS):
        state = tuple(perm[i:i+2] for i in range(0, 6, 2))
        state = sanitize_state(state)
        states.add(state)
    return states


def get_all_possible_states() -> set[State]:
    """Generates all possible states."""
    states: set[State] = get_all_initial_states()

    done = False
    while not done:
        done = True
        new_states = set()
        for state in states:
            for op in get_all_operations(state):
                new_state = op.resultant_state
                if new_state not in new_states:
                    new_states.add(new_state)
                    done = False
        states = new_states

    return states


def get_all_operations(state: State) -> set[Operation]:
    """Generates all possible operations for a given state."""
    state = sanitize_state(state)

    action_set: set[Action] = set()
    for i in range(3):
        for j in range(3):
            if i == j:
                continue
            items = state[i]
            for item in items:
                action_set.add(Action(i, j, item))

    operations: set[Operation] = set()
    for action in action_set:
        sender, receiver, item = action.sender, action.receiver, action.item
        new_state = list(deepcopy(state))
        new_state[sender] = new_state[sender].replace(item, '', 1)
        new_state[receiver] += item
        new_state = sanitize_state(tuple(new_state))
        operations.add(Operation(action, new_state))

    return operations


def create_graph(state: State = INITIAL_STATE) -> StateGraph:
    """Creates a graph of all possible states and operations."""
    state = sanitize_state(state)

    graph: StateGraph = {}
    graph[state] = get_all_operations(state)

    done = False
    while not done:
        done = True
        new_graph = deepcopy(graph)
        for _, ops in graph.items():
            for op in ops:
                new_state = op.resultant_state
                if new_state not in new_graph:
                    new_graph[new_state] = get_all_operations(new_state)
                    done = False
        graph = new_graph

    return graph


def load_graph() -> StateGraph:
    """Loads the graph from a pickle file if it exists, otherwise creates it."""
    graph: StateGraph = {}
    if os.path.exists('graph.pkl'):
        with open('graph.pkl', 'rb') as f:
            graph = pickle.load(f)
    else:
        graph = create_graph()
        with open('graph.pkl', 'wb') as f:
            pickle.dump(graph, f)
    return graph


def find_path(graph: StateGraph, start: State, end: State) -> list[Operation]:
    """Finds a path from the start state to the end state using BFS."""
    start, end = sanitize_state(start), sanitize_state(end)
    if start not in graph or end not in graph:
        return []

    visited: set[State] = set()
    visited.add(start)
    queue: deque[tuple[State, list[Operation]]] = deque([(start, [])])

    while queue:
        current_state, path = queue.popleft()
        if current_state == end:
            return path
        for op in graph[current_state]:
            new_state = op.resultant_state
            if new_state not in visited:
                visited.add(new_state)
                new_path = path + [op]
                queue.append((new_state, new_path))

    return []


def print_all_states() -> None:
    """Prints all states in the keys of the graph."""
    states = get_all_initial_states()
    for state in states:
        print(state)


def print_random_path() -> None:
    """Prints a path from a random start state to a random end state."""
    graph = create_graph()

    start = random.choice(list(graph.keys()))
    end = random.choice(list(graph.keys()))

    path = find_path(graph, start, end)
    print(f'start: {start}, end: {end}')
    for op in path:
        print(op)


def interactive_input():
    """Interactive input to find a path between two states."""
    print('Enter the order of unique items (i.e. XYZ)')
    unique_items = input('>>> ')
    if len(set(unique_items.strip())) != 3:
        print('Invalid number of items')
        return

    print('Enter the starting items on the walls (i.e. XY YX ZZ)')
    user_input = input('>>> ')

    # Validate and parse the input.
    # There can only be two of each unique item in any state.
    # Each player starts with two random items in the inner room.
    start = tuple(user_input.split())

    item_set = {item: 0 for item in unique_items}
    if len(start) != 3:
        return
    for pair in start:
        if len(pair) != 2:
            print(F'Invalid pair {pair} provided')
            return
        for item in pair:
            if item not in unique_items:
                print(F'Invalid item {item} provided')
                return
            item_set[item] += 1
    for k, v in item_set.items():
        if v != 2:
            print(f"There should only be two of {k}.")
            return

    # Each element in final state can't contain the item in the outer room.
    # For example, outer room X must correspond to an inner room of YZ.
    end = tuple(unique_items.replace(c, '', 1) for c in unique_items)

    # Generate the state and graph.
    state = create_state_from_items(unique_items)
    graph = create_graph(state)

    # Find the minimum path from start to end using BFS.
    path = find_path(graph, start, end)
    print(f'start: {start}, end: {end}')
    for op in path:
        print(op)


if __name__ == '__main__':
    interactive_input()
    # print_all_states()
    # print_random_path()
