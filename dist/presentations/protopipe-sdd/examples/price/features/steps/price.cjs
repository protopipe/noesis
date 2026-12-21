const assert = require("node:assert/strict");
const { Given, When, Then } = require("@cucumber/cucumber");

class Checkout {
  constructor(catalog) {
    this.catalog = catalog;
  }

  confirm() {
    return { agreedEur: this.catalog.priceEur };
  }

  display(order, mode) {
    return mode === "live" ? this.catalog.priceEur : order.agreedEur;
  }
}

function deliveryNote(order, mode, catalog) {
  return mode === "live" ? catalog.priceEur : order.agreedEur;
}

Given("a product costs {int} EUR", function (amount) {
  this.mode = this.parameters.mode;
  assert.ok(["live", "snapshot"].includes(this.mode));
  this.catalog = { priceEur: amount };
  this.checkout = new Checkout(this.catalog);
});

Given("Logistics receives an order agreed at {int} EUR", function (amount) {
  this.order = { agreedEur: amount };
});

When("the customer confirms the order", function () {
  this.order = this.checkout.confirm();
});

When("the catalog price changes to {int} EUR", function (amount) {
  this.catalog.priceEur = amount;
});

Then("the catalog returns {int} EUR as an integer", function (amount) {
  assert.ok(Number.isInteger(this.catalog.priceEur));
  assert.equal(this.catalog.priceEur, amount);
});

Then("the order shows {int} EUR", function (amount) {
  assert.equal(this.checkout.display(this.order, this.mode), amount);
});

Then("the delivery note shows {int} EUR", function (amount) {
  assert.equal(deliveryNote(this.order, this.mode, this.catalog), amount);
});

Then("the order and delivery note both show {int} EUR", function (amount) {
  const order = this.checkout.display(this.order, this.mode);
  const note = deliveryNote(this.order, this.mode, this.catalog);
  assert.deepEqual(
    [order, note],
    [amount, amount],
    `expected ${amount} EUR each, got order ${order} and delivery note ${note}`,
  );
});
