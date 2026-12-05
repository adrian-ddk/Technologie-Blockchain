from flask import Flask, jsonify
from blockchain import Blockchain

app = Flask(__name__)

# Złośliwy węzeł używa prawidłowej trudności
fake = Blockchain(difficulty=4)

# Tworzymy łańcuch zawierający 6 bloków
for _ in range(5):
    fake.mine("attacker")

# Zmieniamy kwotę nagrody w bloku nr 2
fake.chain[1]["transactions"][0]["amount"] = 1000

# Ponownie wydobywamy zmieniony blok i wszystkie następne
for i in range(1, len(fake.chain)):
    block = fake.chain[i]

    if i > 1:
        block["previous_hash"] = fake.hash(fake.chain[i - 1])

    fake.proof_of_work(block)


@app.get("/chain")
def chain():
    return jsonify({
        "chain": fake.chain,
        "length": len(fake.chain)
    }), 200


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5003)