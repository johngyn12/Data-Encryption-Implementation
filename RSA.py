import random

# Mathematical helpers
def gcd(a, b):
    while b != 0:
        remainder = a % b
        a = b
        b = remainder
    return a

def extended_gcd(a, b):
    if b == 0:
        return a, 1, 0

    remainder, x1, y1 = extended_gcd(b, a % b)
    x = y1
    y = x1 - (a // b) * y1
    return remainder, x, y

def is_prime(number):
    if number < 2:
        return False

    divisor = 2
    while divisor * divisor <= number:
        if number % divisor == 0:
            return False
        divisor = divisor + 1
    return True

def cal_n(p, q):
    n = p * q
    return n

def euler_totient(p, q):
    phi = (p - 1) * (q - 1)
    return phi

def modular_inverse(a, modulus):
    remainder, x, y = extended_gcd(a, modulus)
    if remainder != 1:
        raise ValueError("Modular inverse does not exist.")
    inverse = x % modulus
    return inverse

def power(base, exponent, modulus):
    # Square and Multiply, without Python pow().
    if exponent < 0:
        raise ValueError("Exponent must be nonnegative.")
    if modulus <= 0:
        raise ValueError("Modulus must be positive.")

    result = 1 % modulus
    base = base % modulus
    while exponent > 0:
        if exponent % 2 == 1:
            result = (result * base) % modulus
        base = (base * base) % modulus
        exponent = exponent // 2
    return result

def enc(plaintext, e, n):
    if plaintext < 0 or plaintext >= n:
        raise ValueError("Plaintext must be between 0 and n - 1.")
    ciphertext = power(plaintext, e, n)
    return ciphertext

def dec(ciphertext, d, n):
    if ciphertext < 0 or ciphertext >= n:
        raise ValueError("Ciphertext must be between 0 and n - 1.")
    plaintext = power(ciphertext, d, n)
    return plaintext

def read_integer(prompt):
    while True:
        try:
            value = int(input(prompt))
            return value
        except ValueError:
            print("Please enter a valid decimal integer.")

def read_mode():
    while True:
        print("1. Manual")
        print("2. Auto")
        mode = input("Choose input mode: ").strip()
        if mode == "1" or mode == "2":
            return mode
        print("Invalid choice.")

def read_method(name):
    while True:
        print("Input for", name)
        print("1. Manual")
        print("2. Random")
        method = input("Choose: ").strip()
        if method == "1" or method == "2":
            return method
        print("Invalid choice.")

def read_prime(name):
    while True:
        number = read_integer("Enter prime " + name + " (2..100): ")
        if number < 2 or number > 100:
            print("Prime must be between 2 and 100.")
        elif not is_prime(number):
            print("This number is not prime.")
        else:
            return number

def read_primes(mode):
    if mode == "2":
        primes = []
        for number in range(2, 101):
            if is_prime(number):
                primes.append(number)

        while True:
            p = random.choice(primes)
            q = random.choice(primes)
            if p != q:
                phi = euler_totient(p, q)
                if phi > 2:
                    return p, q
    else:
        while True:
            p = read_prime("p")
            q = read_prime("q")
            if p == q:
                print("p and q must be different.")
            elif euler_totient(p, q) <= 2:
                print("Choose another pair: phi must be greater than 2.")
            else:
                return p, q

def valid_exponent(exponent, phi):
    if exponent <= 1 or exponent >= phi:
        return False
    if gcd(exponent, phi) != 1:
        return False
    return True

def read_exponent(name, phi, mode):
    method = "1"
    if mode == "2":
        method = read_method(name)

    if method == "2":
        candidates = []
        for exponent in range(2, phi):
            if valid_exponent(exponent, phi):
                candidates.append(exponent)
        exponent = random.choice(candidates)
        return exponent
    else:
        while True:
            exponent = read_integer("Enter " + name + ": ")
            if valid_exponent(exponent, phi):
                return exponent
            print("Require 1 < exponent < phi and gcd(exponent, phi) = 1.")

def read_message(name, n, mode):
    method = "1"
    if mode == "2":
        method = read_method(name)

    if method == "2":
        value = random.randint(0, n - 1)
        return value
    else:
        while True:
            value = read_integer("Enter " + name + ": ")
            if value >= 0 and value < n:
                return value
            print("Value must be between 0 and", n - 1)

def rsa_menu():
    while True:
        print("\nRSA simulation")
        print("1. Generate keys")
        print("2. Encrypt")
        print("3. Decrypt")
        print("0. Exit")
        choice = input("Enter choice: ").strip()

        if choice == "0":
            print("Bye.")
            break
        if choice != "1" and choice != "2" and choice != "3":
            print("Invalid choice.")
            continue

        mode = read_mode()
        p, q = read_primes(mode)
        n = cal_n(p, q)
        phi = euler_totient(p, q)
        print("p =", p)
        print("q =", q)
        print("n =", n)
        print("phi(n) =", phi)

        if choice == "1" or choice == "2":
            e = read_exponent("e", phi, mode)
            d = modular_inverse(e, phi)
        else:
            d = read_exponent("d", phi, mode)
            e = modular_inverse(d, phi)

        print("Encryption key e =", e)
        print("Decryption key d =", d)

        if choice == "2":
            plaintext = read_message("plaintext", n, mode)
            ciphertext = enc(plaintext, e, n)
            print("Plaintext =", plaintext)
            print("Ciphertext =", ciphertext)
        elif choice == "3":
            ciphertext = read_message("ciphertext", n, mode)
            plaintext = dec(ciphertext, d, n)
            print("Ciphertext =", ciphertext)
            print("Plaintext =", plaintext)

if __name__ == "__main__":
    try:
        rsa_menu()
    except (KeyboardInterrupt, EOFError):
        print("\nBye.")