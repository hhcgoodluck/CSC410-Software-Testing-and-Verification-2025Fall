from urllib.parse import urlparse
import random 

# Adaped from https://www.fuzzingbook.org/html/MutationFuzzer.html

# Check whether a string is a "valid" url
# This is a simplified version where we only check the prefix scheme "http://" or "https://"
def http_program(url: str) -> bool:
    supported_schemes = ["http", "https"]
    result = urlparse(url)
    if result.scheme not in supported_schemes:
        raise ValueError("Scheme must be one of " + 
                         repr(supported_schemes))
    if result.netloc == '':
        raise ValueError("Host must be non-empty")
    return True

def is_valid_url(url: str) -> bool:
    try:
        result = http_program(url)
        return True
    except ValueError:
        return False

# Mutation operators
# for each operator return the mutated string and an description of what changed
def delete_random_character(s: str):
    """Returns s with a random character deleted"""
    if s == "":
        return s
    pos = random.randint(0, len(s) - 1)
    descr = f"Deleting {repr(s[pos])} at {pos}"
    return s[:pos] + s[pos + 1:], descr

def insert_random_character(s: str):
    """Returns s with a random character inserted"""
    pos = random.randint(0, len(s))
    random_character = chr(random.randrange(32, 127))
    descr = f"Inserting {repr(random_character)} at {pos}"
    return s[:pos] + random_character + s[pos:], descr

def flip_random_character(s):
    """Returns s with a random bit flipped in a random position"""
    if s == "": return s
    pos = random.randint(0, len(s) - 1)
    c = s[pos]
    bit = 1 << random.randint(0, 6)
    new_c = chr(ord(c) ^ bit)
    return s[:pos] + new_c + s[pos + 1:], f"Flip a bit in {repr(c)} giving {repr(new_c)}"

# Randomly choose a mutation operator
# return the mutated string and description of mutation
def mutate(s: str):
    """Return s with a random mutation applied"""
    mutators = [
        delete_random_character,
        insert_random_character,
        flip_random_character
    ]
    mutator = random.choice(mutators)
    return mutator(s)

seed_input = "http://www.google.com/search?q=fuzzing"
valid_inputs = set()
trials = 20
mutations = 20
inp = seed_input

ok_mutations = 0
print(seed_input)

for i in range(mutations):
    candidate, description = mutate(inp)
    print(description)
    if is_valid_url(candidate):
        print("OK")
        inp = candidate 
        ok_mutations +=1
        print(inp)
    else: 
        print("Reject")

print(f"Final mutant: {inp}")

print(f"{ok_mutations/mutations*100}% of mutations were kept")