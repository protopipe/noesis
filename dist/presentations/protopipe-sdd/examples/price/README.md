# Hypothetical example · A confirmed order keeps its price

A product costs €100 when a customer confirms an order. A catalog update then raises the current price to €120. The confirmed order and its priced delivery note should still show €100.

## Run the four scenarios

Use Node.js 22 or 24 or newer LTS and run these commands in this directory. The example uses Cucumber-JS 13.3.0 and the JavaScript step definitions in `features/steps/price.cjs`.

```sh
npm ci
npm run test:live
```

The live-price version intentionally exits with status 1. The three local tests pass. The catalog publishes an integer, Checkout displays €100 at confirmation, and Logistics prints €100 against a catalog fixture with the same price. The shared scenario changes the catalog price after confirmation. It fails with order price €120 and delivery note price €120, both expected to be €100.

```sh
npm test
```

All four scenarios pass. Checkout and Logistics read the agreed amount saved at confirmation. The current catalog price still reaches €120. To isolate a group, add `-- --tags @local` or `-- --tags @shared` to either test command.

This in-memory example uses whole euros, one order and sequential calls. It leaves open-cart policy, network contracts, persistence, discounts, concurrency and real service integration to the implementation team. The scenarios check visible prices. An architectural restriction on live catalog calls needs a separate check.

## Reproduce the input count

```sh
npm run count
```

The script counts two inputs with the same request, Gherkin file, JavaScript bindings and three named rule documents. Using the complete documents yields 2,163 input tokens under `o200k_base`. Using selected sections yields 955. The script reads the approved M-008, M-010 and M-017 documents in the repository or the copies in this standalone archive.

These counts describe the assembled text. Retrieval, chat history, model output, retries, tool calls and the accuracy of a model's response were outside the measurement.
