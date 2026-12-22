import math
import z3 as z


def make_constraints_next(n_constraints: int, slope: int = 0x5DEECE66D, intercept: int = 0xB, gen_bits=31):
    # Define some constants
    addend = z.BitVecVal(intercept, 64)
    multiplier = z.BitVecVal(slope, 64)
    mask = z.BitVecVal((1 << 48) - 1, 64)

    # Define symbolic variables for the seed variable
    seeds = {f'seed_{i}': z.BitVec(f'seed_{i}', 64) for i in range(n_constraints)}

    constraints = []

    # Build constraints for the state transition in Random.next()
    for i in range(1, n_constraints):
        constraints.append(seeds[f'seed_{i}'] == z.simplify((seeds[f'seed_{i - 1}'] * multiplier + addend) & mask))

    if isinstance(gen_bits, int):
        gen_bits = [gen_bits] * (n_constraints - 1)

    # Define symbolic variables for the output from next()
    next_outputs = {f'next_output_{i}': z.BitVec(f'output{i}', 32) for i in range(1, n_constraints)}

    # Build the constraints for the return value: (int) (seed >>> (48 - bits))
    for i in range(1, n_constraints):
        constraints.append(
            next_outputs[f'next_output_{i}']
            == z.simplify(z.Extract(31, 0, z.LShR(seeds[f'seed_{i}'], 48 - gen_bits[i - 1]))))

    return constraints, seeds, next_outputs


def find_seed_nextDouble(doubles: list, slope: int = 0x5DEECE66D, intercept: int = 0xB):
    # Define some constants
    multiplier = z.BitVecVal(slope, 64)
    mask = z.BitVecVal((1 << 48) - 1, 64)

    # Each nextDouble() consumes next(26) then next(27).
    # Generate one extra double of state so the model can predict the next value.
    n = len(doubles)
    next_constraints, seeds, next_outputs = make_constraints_next(
        n_constraints=2 * n + 3,
        slope=slope,
        intercept=intercept,
        gen_bits=[26, 27] * (n + 1))

    # Define a symbolic variable that we'll use to get the value that instantiated Random()
    original_seed = z.BitVec('original_seed', 64)

    # Build a solver object
    s = z.Solver()

    # Build a constraint that relates seed_0 and the value used to instantiate Random()
    s.add(seeds['seed_0'] == (original_seed ^ multiplier) & mask)

    # Next let's add the constraints we've built for next()
    s.add(next_constraints)

    # nextDouble() returns (((long) next(26) << 27) + next(27)) / (double) (1L << 53).
    # The numerator is a 53-bit integer and is exactly recoverable from the double.
    for i, d in enumerate(doubles):
        m = int(math.ldexp(d, 53))
        s.add(next_outputs[f'next_output_{2 * i + 1}'] == m >> 27)
        s.add(next_outputs[f'next_output_{2 * i + 2}'] == m & ((1 << 27) - 1))

    # Lastly, let's return all the objects we've constructed so far
    return s, original_seed, seeds, next_outputs


if __name__ == '__main__':
    known_doubles = [0.5091803026618549, 0.543872007236588, 0.7885421594910614, 0.582362993865835]

    solver, original_seed, seeds, next_outputs = find_seed_nextDouble(known_doubles[:2])

    # Lets take a look at our constraints before trying to solve them
    print(solver)

    # Check if there is a solution
    print(solver.check())

    if solver.check() == z.sat:
        model = solver.model()
        high = model.eval(next_outputs['next_output_5'], model_completion=True).as_long()
        low = model.eval(next_outputs['next_output_6'], model_completion=True).as_long()
        predicted = math.ldexp(float((high << 27) + low), -53)
        print(predicted)
        assert(predicted == known_doubles[2])
    else:
        print("Didn't find a solution")
