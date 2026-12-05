import hashlib
import json
import requests
from time import time
from urllib.parse import urlparse

class Blockchain:
    def __init__(self, difficulty=4):
        self.chain = []
        self.current_transactions = []
        self.difficulty = difficulty
        self.nodes = set()
        self.create_genesis_block()

    def create_genesis_block(self):
        genesis = {
            "index": 1,
            "timestamp": 0,
            "transactions": [],
            "nonce": 0,
            "previous_hash": "0" * 64,
        }
        self.chain.append(genesis)

    @staticmethod
    def hash(block):
        block_string = json.dumps(block, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    @property
    def last_block(self):
        return self.chain[-1]

    def new_transaction(self, sender, recipient, amount):
        if (
            not isinstance(amount, (int, float))
            or isinstance(amount, bool)
            or amount <= 0
        ):
            raise ValueError("Kwota musi być liczbą dodatnią")

        if not isinstance(sender, str) or not sender.strip():
            raise ValueError("Nadawca nie może być pusty")

        if not isinstance(recipient, str) or not recipient.strip():
            raise ValueError("Odbiorca nie może być pusty")

        if sender == recipient:
            raise ValueError("Nadawca i odbiorca muszą być różni")

        if self.get_balance(sender) < amount:
            raise ValueError("Brak wystarczających środków")

        self.current_transactions.append({
            "sender": sender,
            "recipient": recipient,
            "amount": amount,
        })

        return self.last_block["index"] + 1

    def get_balance(self, address):
        saldo = 0

        for block in self.chain:
            for tx in block["transactions"]:
                if tx["recipient"] == address:
                    saldo += tx["amount"]

                if tx["sender"] == address:
                    saldo -= tx["amount"]

        for tx in self.current_transactions:
            if tx["recipient"] == address:
                saldo += tx["amount"]

            if tx["sender"] == address:
                saldo -= tx["amount"]

        return saldo

    def proof_of_work(self, block):
        block["nonce"] = 0
        computed_hash = self.hash(block)

        while not computed_hash.startswith("0" * self.difficulty):
            block["nonce"] += 1
            computed_hash = self.hash(block)

        return computed_hash

    def mine(self, miner_address):
        reward = {
            "sender": "0",
            "recipient": miner_address,
            "amount": 1,
        }

        block = {
            "index": len(self.chain) + 1,
            "timestamp": time(),
            "transactions": [reward] + self.current_transactions,
            "nonce": 0,
            "previous_hash": self.hash(self.last_block),
        }

        self.proof_of_work(block)
        self.current_transactions = []
        self.chain.append(block)

        return block

    def valid_chain(self, chain):
        if not isinstance(chain, list) or not chain:
            return False

        if chain[0] != self.chain[0]:
            return False

        for i in range(1, len(chain)):
            previous, block = chain[i - 1], chain[i]

            if block["previous_hash"] != self.hash(previous):
                return False

            if not self.hash(block).startswith("0" * self.difficulty):
                return False

        return True

    def register_node(self, address):
        parsed = urlparse(address)

        if parsed.netloc:
            self.nodes.add(parsed.netloc)
        elif parsed.path:
            self.nodes.add(parsed.path)
        else:
            raise ValueError("Niepoprawny adres węzła")

    def resolve_conflicts(self):
        new_chain = None
        max_length = len(self.chain)

        # Szukamy najdłuższego poprawnego łańcucha
        for node in self.nodes:
            try:
                response = requests.get(
                    f"http://{node}/chain",
                    timeout=5
                )
            except requests.RequestException:
                continue

            if response.status_code != 200:
                continue

            try:
                chain = response.json()["chain"]

                valid = (
                    len(chain) > max_length
                    and self.valid_chain(chain)
                )

            except (ValueError, KeyError, TypeError, IndexError):
                continue

            if valid:
                max_length = len(chain)
                new_chain = chain

        # Nie znaleziono dłuższego poprawnego łańcucha
        if new_chain is None:
            return False

        # Zapamiętujemy transakcje ze starego łańcucha
        old_transactions = []

        for block in self.chain:
            old_transactions.extend(block["transactions"])

        # Zapamiętujemy także dotychczasowe oczekujące transakcje
        old_transactions.extend(self.current_transactions)

        # Zbieramy transakcje już zapisane w nowym łańcuchu
        new_transactions = []

        for block in new_chain:
            new_transactions.extend(block["transactions"])

        # Przyjmujemy nowy łańcuch
        self.chain = new_chain
        self.current_transactions = []

        # Próbujemy odzyskać transakcje ze starego łańcucha
        for tx in old_transactions:

            # Pomijamy nagrody za wydobycie bloków
            if tx["sender"] == "0":
                continue

            # Pomijamy transakcje obecne już w nowym łańcuchu
            if tx in new_transactions:
                continue

            # Nie dodajemy tej samej transakcji dwa razy
            if tx in self.current_transactions:
                continue

            try:
                # new_transaction ponownie sprawdza saldo nadawcy
                self.new_transaction(
                    tx["sender"],
                    tx["recipient"],
                    tx["amount"]
                )

            except (ValueError, KeyError, TypeError):
                # Brak środków lub niepoprawne dane
                continue

        return True


def symuluj_atak(bc_atak):
    start = time()

    for i in range(1, len(bc_atak.chain)):
        current_block = bc_atak.chain[i]

        if i > 1:
            current_block["previous_hash"] = bc_atak.hash(
                bc_atak.chain[i - 1]
            )

        bc_atak.proof_of_work(current_block)

    return time() - start


if __name__ == "__main__":
    # bc = Blockchain(difficulty=4)
    # bc.new_transaction("Alice", "Bob", 5)
    # bc.mine(miner_address="miner-1")
    # bc.new_transaction("Bob", "Carol", 2)
    # bc.mine(miner_address="miner-1")
    # bc.new_transaction("Carol", "David", 1)
    # bc.mine(miner_address="miner-1")
    # bc.new_transaction("David", "Eve", 3)
    # bc.mine(miner_address="miner-1")
    # bc.new_transaction("Eve", "Frank", 2)
    # start = time()
    # block = bc.mine(miner_address="miner-1")
    # print(f"Blok {block['index']} wydobyty w {time() - start:.2f} s, "
    #       f"nonce={block['nonce']}")
    # for block in bc.chain:
    #     print("Blok:", block["index"])
    #     print("Transakcje:", block["transactions"])
    #     print("hash:", bc.hash(block))
    #     print("-" * 70)
    # print("Łańcuch poprawny:", bc.valid_chain(bc.chain))

    # print("\nBadanie wpływu trudności:")
    #
    # for d in range(1, 7):
    #     bc_test = Blockchain(difficulty=d)
    #     czasy = []
    #     nonces = []
    #     liczba_blokow = 1 if d == 6 else 5
    #
    #     for i in range(liczba_blokow):
    #         start = time()
    #
    #         block = bc_test.mine(miner_address="miner-1")
    #
    #         czasy.append(time() - start)
    #         nonces.append(block["nonce"])
    #
    #     sredni_czas = sum(czasy) / liczba_blokow
    #     srednie_nonce = sum(nonces) / liczba_blokow
    #
    #     print(f"Trudność {d}: nonce={srednie_nonce:.2f}, "
    #           f"czas={sredni_czas:.4f} s")

    # print("\n2.3 Atak na integralność łańcucha")
    #
    # bc_atak = Blockchain(difficulty=4)
    #
    # for i in range(4):
    #     bc_atak.new_transaction("Alice", "Bob", 5)
    #     bc_atak.mine(miner_address="miner-1")
    #
    # print("Przed zmianą:", bc_atak.valid_chain(bc_atak.chain))
    #
    # bc_atak.chain[1]["transactions"][1]["amount"] = 500
    #
    # print("Po zmianie:", bc_atak.valid_chain(bc_atak.chain))
    #
    # czas_ataku = symuluj_atak(bc_atak)
    #
    # print("Czas ataku:", round(czas_ataku, 4), "s")
    # print("Po naprawie:", bc_atak.valid_chain(bc_atak.chain))

    # try:
    #     bc.new_transaction("", "Bob", 5)
    # except ValueError as e:
    #     print("Odrzucono transakcję:", e)

    print("\n2.4 Walidacja transakcji")

    bc_test = Blockchain(difficulty=2)
    bc_test.mine(miner_address="Alice")

    print("Saldo Alice:", bc_test.get_balance("Alice"))

    bc_test.new_transaction("Alice", "Bob", 1)

    print(
        "Saldo Alice po transakcji:",
        bc_test.get_balance("Alice")
    )
    print("Saldo Bob:", bc_test.get_balance("Bob"))

    try:
        bc_test.new_transaction("", "Bob", 5)
    except ValueError as e:
        print("Odrzucono transakcję:", e)

    try:
        bc_test.new_transaction("Alice", "Bob", 5)
    except ValueError as e:
        print("Odrzucono transakcję:", e)