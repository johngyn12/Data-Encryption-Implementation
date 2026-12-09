P10 = [3, 5, 2, 7, 4, 10, 1, 9, 8, 6]
P8 = [6, 3, 7, 4, 8, 5, 10, 9]

IP = [2, 6, 3, 1, 4, 8, 5, 7]
IP_INVERSE = [4, 1, 3, 5, 7, 2, 8, 6]

EP = [4, 1, 2, 3, 2, 3, 4, 1]
P4 = [2, 4, 3, 1]

S0 = [
    [1, 0, 3, 2],
    [3, 2, 1, 0],
    [0, 2, 1, 3],
    [3, 1, 3, 2]
]

S1 = [
    [0, 1, 2, 3],
    [2, 0, 1, 3],
    [3, 0, 1, 3],
    [2, 1, 0, 3]
]

def is_binary(bits, length):
    if len(bits) != length:
        return False

    for bit in bits:
        if bit != "0" and bit != "1":
            return False

    return True

def read_binary(prompt, length):
    while True:
        bits = input(prompt).strip()

        if is_binary(bits, length):
            return bits

        print("Please enter exactly", length, "binary digits.")

def permutation(bits, table):
    result = ""

    for position in table:
        # Convert one-based position to Python index.
        result = result + bits[position - 1]

    return result

def left_shift(bits, count):
    # Circular left shft, one position at a time.
    for step in range(count):
        first_bit = bits[0]
        remaining_bits = bits[1:]
        bits = remaining_bits + first_bit

    return bits

def xor_bits(first, second):
    result = ""

    for index in range(len(first)):
        if first[index] == second[index]:
            result = result + "0"
        else:
            result = result + "1"

    return result

def sbox_lookup(bits, table):
    # Outer bits determine the row.
    row_bits = bits[0] + bits[3]

    # Inner bits determine the column.
    column_bits = bits[1] + bits[2]

    row = int(row_bits, 2)
    column = int(column_bits, 2)

    value = table[row][column]

    if value == 0:
        result = "00"
    elif value == 1:
        result = "01"
    elif value == 2:
        result = "10"
    else:
        result = "11"

    return result

def swap_halves(bits):
    left = bits[:4]
    right = bits[4:]

    return right + left


def generate_keys(key):
    print("\n--- Generate subkeys ---")

    # 1. Apply P10.
    permuted_key = permutation(key, P10)
    print("P10:", permuted_key)

    # 2. Split into two five-bit halves.
    left = permuted_key[:5]
    right = permuted_key[5:]

    print("Split:", left, "|", right)

    # 3. Shift each half left by one.
    left = left_shift(left, 1)
    right = left_shift(right, 1)

    print("LS-1:", left, "|", right)

    # 4. Combine and apply P8 to obtain K1.
    combined = left + right
    k1 = permutation(combined, P8)

    print("K1:", k1)

    # 5. Shift the CURRENT halves by two more positions.
    left = left_shift(left, 2)
    right = left_shift(right, 2)

    print("LS-2:", left, "|", right)

    # 6. Combine and apply P8 to obtain K2.
    combined = left + right
    k2 = permutation(combined, P8)

    print("K2:", k2)

    return k1, k2


def round_function(right, subkey):
    # 1. Expand/permutate four bits into eight bits.
    expanded = permutation(right, EP)
    print("E/P(R):", expanded)

    # 2. XOR with the eight-bit subkey.
    mixed = xor_bits(expanded, subkey)
    print("XOR key:", mixed)

    # 3. Split into two four-bit groups.
    first_group = mixed[:4]
    second_group = mixed[4:]

    print("S-box input:", first_group, "|", second_group)

    # 4. Each S-box produces two bits.
    first_output = sbox_lookup(first_group, S0)
    second_output = sbox_lookup(second_group, S1)

    print("S-box output:", first_output, "|", second_output)

    # 5. Combine the outputs and apply P4.
    combined = first_output + second_output
    result = permutation(combined, P4)

    print("P4:", result)

    return result

def fk(block, subkey):
    left = block[:4]
    right = block[4:]

    print("L:", left)
    print("R:", right)
    print("Subkey:", subkey)

    # Calculate F(R, subkey).
    function_output = round_function(right, subkey)

    # Change the left half; preserve the right half.
    new_left = xor_bits(left, function_output)

    print("L XOR F:", new_left)

    result = new_left + right
    print("Round output:", new_left, "|", right)

    return result


def sdes(block, key, decrypt):
    if not is_binary(block, 8):
        raise ValueError("Block must contain exactly 8 binary digits.")

    if not is_binary(key, 10):
        raise ValueError("Key must contain exactly 10 binary digits.")

    # Step 1: Generate both subkeys.
    k1, k2 = generate_keys(key)

    # Decryption reverses the subkey order.
    if decrypt:
        first_key = k2
        second_key = k1
    else:
        first_key = k1
        second_key = k2

    # Step 2: Initial permutation.
    print("\n--- Initial permutation ---")

    block = permutation(block, IP)
    print("IP:", block)

    # Step 3: First round.
    print("\n--- Round 1 ---")

    block = fk(block, first_key)

    # Step 4: Swap the two halves.
    print("\n--- Swap halves ---")

    block = swap_halves(block)
    print("SW:", block[:4], "|", block[4:])

    # Step 5: Second round.
    print("\n--- Round 2 ---")

    block = fk(block, second_key)

    # Step 6: Inverse initial permutation.
    # No swap after round 2.
    print("\n--- Final permutation ---")

    result = permutation(block, IP_INVERSE)
    print("IP inverse:", result)

    return result


def sdes_menu():
    while True:
        print("\nS-DES simulation")
        print("1. Encrypt")
        print("2. Decrypt")
        print("0. Exit")

        choice = input("Enter choice: ").strip()

        if choice == "0":
            print("Bye.")
            break

        elif choice == "1":
            plaintext = read_binary("Plaintext (8 bits): ", 8)
            key = read_binary("Key (10 bits): ", 10)

            ciphertext = sdes(plaintext, key, False)

            print("\nCiphertext =", ciphertext)

        elif choice == "2":
            ciphertext = read_binary("Ciphertext (8 bits): ", 8)
            key = read_binary("Key (10 bits): ", 10)

            plaintext = sdes(ciphertext, key, True)

            print("\nPlaintext =", plaintext)

        else:
            print("Invalid choice.")

if __name__ == "__main__":
    try:
        sdes_menu()
    except (KeyboardInterrupt, EOFError):
        print("\nBye.")