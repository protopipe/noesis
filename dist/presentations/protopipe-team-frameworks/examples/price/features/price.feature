Feature: A confirmed order keeps the agreed price
  Background:
    Given a product costs 100 EUR

  @local
  Scenario: Catalog publishes a new price
    When the catalog price changes to 120 EUR
    Then the catalog returns 120 EUR as an integer

  @local
  Scenario: Checkout displays the purchase price at confirmation
    When the customer confirms the order
    Then the order shows 100 EUR

  @local
  Scenario: Logistics prints a price for the supplied order
    Given Logistics receives an order agreed at 100 EUR
    Then the delivery note shows 100 EUR

  @shared
  Scenario: Repricing after confirmation
    Given the customer confirms the order
    When the catalog price changes to 120 EUR
    Then the catalog returns 120 EUR as an integer
    And the order and delivery note both show 100 EUR
