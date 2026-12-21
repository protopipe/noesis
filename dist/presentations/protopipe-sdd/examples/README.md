# One payment after a retry

Run these commands from this directory in a Noesis checkout. The example assumes one capture per order. An in-memory provider accepts the first capture for each key. The customer loses the first reply and retries from either the same phone or a laptop.

## Run the acceptance check

Use a Python 3.12 virtual environment.

```sh
python -m pip install behave==1.3.3
behave -D key_scope=device
```

This command intentionally exits with status 1. The original device still works, but switching devices changes the key from `(A, phone)` to `(A, laptop)`. The second capture fails the assertion with `expected 1, observed 2`.

```sh
behave
```

Both scenarios now pass. The provider receives the same order ID on each attempt. A production integration also needs a persistent key per payment intent, provider-specific retention rules and checks for concurrent requests, separate orders and legitimate new attempts.

## Count the input tokens

Use Node.js and npm. The tokenizer ships with its vocabulary and runs locally.

```sh
deps=$(mktemp -d)
npm install --prefix "$deps" --ignore-scripts js-tiktoken@1.0.21
NODE_PATH="$deps/node_modules" node count.cjs
```

Both prompts contain the same request, feature, Python steps and names of the three Noesis files. The full version includes each complete mechanic. The focused version includes the synthetic validation option and domain constraints from M-008 and the enforced behaviors from M-010 and M-017. This omits background, other validation paths and constraints that can matter for a broader design review.

With the Noesis documents at `371e163`, the inputs use **1,884** and **676** tokens respectively under `o200k_base`. The counts will change when these inputs change. The calculation covers the assembled text only. It excludes retrieval, chat history, tool calls, model output and retries. It measures context selection within this example. Comparing frameworks or model quality would require running the same change against each workflow and checking equivalent outcomes.
