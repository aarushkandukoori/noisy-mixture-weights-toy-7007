'''Exact toy model of a target split among members by a soft partition.

Toy illustration on synthetic data, standard library only.

Setup. The target p(x) lives on a small grid. A soft partition gives member k
a share f_k(x), and the shares sum to 1 in every cell. Member k is assumed to
sample exactly from p_k(x) = p(x) f_k(x) / Z_k. If members are then mixed with
weights proportional to Z_k, the shares cancel and the mixture equals p.

Here each weight uses a noisy value, log Z_k + e_k, and we measure how far the
mixture moves. Members are perfect samplers, so log Z error is the only error.
'''

import math
import random
from operator import mul

SIDE = 32                  # the grid is SIDE by SIDE cells
BLOCK = 8                  # each mode sits in the middle of one block
PER_SIDE = SIDE // BLOCK
N_MODES = PER_SIDE ** 2    # also the number of members, one centred per mode
BUMP_SD = 1.5              # width of each mode, in cells
BACKGROUND = 0.01          # small reward everywhere between the modes

CELLS = [(x, y) for x in range(SIDE) for y in range(SIDE)]
CENTRES = [(BLOCK * i + (BLOCK - 1) / 2, BLOCK * j + (BLOCK - 1) / 2)
           for i in range(PER_SIDE) for j in range(PER_SIDE)]


def squared_distance(a, b):
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2


def block_of(cell):
    '''Index of the mode block that contains this cell.'''
    return (cell[0] // BLOCK) * PER_SIDE + cell[1] // BLOCK


def make_target(seed):
    '''Normalised synthetic target: 16 bumps with random heights.'''
    rng = random.Random(seed)
    heights = [rng.uniform(0.5, 1.5) for _ in CENTRES]
    reward = []
    for cell in CELLS:
        value = BACKGROUND
        for height, centre in zip(heights, CENTRES):
            value += height * math.exp(
                -squared_distance(cell, centre) / (2 * BUMP_SD ** 2))
        reward.append(value)
    total = sum(reward)
    return [value / total for value in reward]


def soft_shares(cell, width):
    '''Softmax shares of one cell. A larger width means more overlap.'''
    logits = [-squared_distance(cell, c) / (2 * width ** 2) for c in CENTRES]
    top = max(logits)
    raw = [math.exp(value - top) for value in logits]
    total = sum(raw)
    return [value / total for value in raw]


class ToyMixture:
    '''A target, a soft partition of it, and the exact member samplers.'''

    def __init__(self, target, width):
        self.target = target
        self.shares = [soft_shares(cell, width) for cell in CELLS]
        # The target sums to 1, so these exact Z values also sum to 1.
        self.z = [sum(p * row[k] for p, row in zip(target, self.shares))
                  for k in range(N_MODES)]
        # members[x][k] is the probability that member k samples cell x.
        self.members = [[p * f / z for f, z in zip(row, self.z)]
                        for p, row in zip(target, self.shares)]
        # The same quantities, summed over the block around each mode.
        self.target_block = [0.0] * N_MODES
        self.member_block = [[0.0] * N_MODES for _ in range(N_MODES)]
        for cell, p, row in zip(CELLS, target, self.members):
            block = block_of(cell)
            self.target_block[block] += p
            for k, value in enumerate(row):
                self.member_block[block][k] += value

    def compare(self, errors):
        '''Mix with weights from log Z + errors and compare with the target.

        Returns the total variation distance, and the lowest ratio of mixture
        mass to target mass over the 16 modes.
        '''
        raw = [z * math.exp(e) for z, e in zip(self.z, errors)]
        total = sum(raw)
        weights = [value / total for value in raw]
        distance = 0.5 * sum(abs(sum(map(mul, row, weights)) - p)
                             for row, p in zip(self.members, self.target))
        lowest = min(sum(map(mul, row, weights)) / mass
                     for row, mass in zip(self.member_block,
                                          self.target_block))
        return distance, lowest

    def first_order_tv(self, sd):
        '''Expected distance for small independent normal log Z errors.

        To first order the mixture over target ratio in cell x is
        1 + sum_k (f_k(x) - Z_k) e_k. This is normal with variance
        sd^2 sum_k (f_k(x) - Z_k)^2, and a normal variable with standard
        deviation s has mean absolute value s sqrt(2 / pi).
        '''
        spread = 0.0
        for p, row in zip(self.target, self.shares):
            spread += p * math.sqrt(sum((f - z) ** 2
                                        for f, z in zip(row, self.z)))
        return 0.5 * sd * math.sqrt(2 / math.pi) * spread

    def modes_per_member(self):
        '''Effective number of modes a member covers, averaged by weight.

        For each member this is exp(entropy) of its mass over the blocks. It
        is 1 if all mass is in one block, and 16 if it is spread evenly.
        '''
        average = 0.0
        for k in range(N_MODES):
            masses = [self.member_block[b][k] for b in range(N_MODES)]
            entropy = -sum(m * math.log(m) for m in masses if m > 0)
            average += self.z[k] * math.exp(entropy)
        return average


def evaluate(mixture, sd, draws):
    '''Average distance and lowest mode ratio over the error draws.'''
    total_distance = 0.0
    total_lowest = 0.0
    for draw in draws:
        distance, lowest = mixture.compare([sd * value for value in draw])
        total_distance += distance
        total_lowest += lowest
    return total_distance / len(draws), total_lowest / len(draws)
