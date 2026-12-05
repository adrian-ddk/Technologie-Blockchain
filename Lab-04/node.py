from argparse import ArgumentParser
from uuid import uuid4
from flask import Flask, jsonify, request
from blockchain import Blockchain

app = Flask(__name__)
node_identifier = str(uuid4()).replace("-", "")
blockchain = Blockchain()

@app.get("/chain")
def full_chain():
    return jsonify({
        "chain": blockchain.chain,
        "length": len(blockchain.chain)
    }), 200


@app.post("/transactions/new")
def new_transaction():
    values = request.get_json(silent=True)

    if not isinstance(values, dict):
        return jsonify({"error": "Niepoprawny format JSON"}), 400

    required = ["sender", "recipient", "amount"]

    if not all(k in values for k in required):
        return jsonify({
            "error": "Brak wymaganych pol: sender, recipient, amount"
        }), 400

    unexpected = set(values) - set(required)

    if unexpected:
        return jsonify({
            "error": "Nieoczekiwane pola: " + ", ".join(sorted(unexpected))
        }), 400

    try:
        index = blockchain.new_transaction(
            values["sender"],
            values["recipient"],
            values["amount"]
        )
    except ValueError as e:
        return jsonify({"error": str(e)}), 400

    return jsonify({
        "message": f"Transakcja zostanie dodana do bloku {index}"
    }), 201


@app.post("/mine")
def mine():
    block = blockchain.mine(node_identifier)

    return jsonify({
        "message": "Wydobyto nowy blok",
        "block": block,
        "hash": blockchain.hash(block),
    }), 200


@app.get("/transactions/pending")
def pending_transactions():
    transactions = blockchain.current_transactions

    return jsonify({
        "transactions": transactions,
        "count": len(transactions)
    }), 200


@app.get("/block/<int:index>")
def get_block(index):
    if 1 <= index <= len(blockchain.chain):
        return jsonify(blockchain.chain[index - 1]), 200

    return jsonify({"error": "Blok nie istnieje"}), 404


@app.post("/nodes/register")
def register_nodes():
    values = request.get_json(silent=True) or {}
    nodes = values.get("nodes")

    if not isinstance(nodes, list) or not nodes:
        return jsonify({
            "error": "Podaj liste wezlow w polu 'nodes'"
        }), 400

    for node in nodes:
        blockchain.register_node(node)

    return jsonify({
        "message": "Dodano wezly",
        "total_nodes": sorted(blockchain.nodes)
    }), 201


@app.post("/nodes/resolve")
def consensus():
    replaced = blockchain.resolve_conflicts()

    if replaced:
        message = "Lancuch zostal zastapiony"
    else:
        message = "Lancuch lokalny jest aktualny"

    return jsonify({
        "message": message,
        "chain": blockchain.chain
    }), 200


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("-p", "--port", default=5000, type=int)
    args = parser.parse_args()

    app.run(host="127.0.0.1", port=args.port)