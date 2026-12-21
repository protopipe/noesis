Feature: Payment retries after a lost reply
  Scenario: The customer switches devices
    Given the provider captured order A but the phone lost the reply
    When the customer retries order A on a laptop
    Then order A has 1 charge

  Scenario: The customer retries on the original device
    Given the provider captured order A but the phone lost the reply
    When the customer retries order A on a phone
    Then order A has 1 charge
