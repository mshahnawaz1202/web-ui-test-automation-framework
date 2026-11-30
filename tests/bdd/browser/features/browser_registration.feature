@registration @browser
Feature: Registration through a real browser

  @BDD-B05
  Scenario: A visitor registers with valid details in the browser
    Given the visitor is on the browser registration page
    When the visitor registers "bddreguser" with valid details
    Then the browser shows the login page with a success message

  @BDD-B06
  Scenario: Registration rejects an existing username in the browser
    Given the browser user "bddreguser" already exists
    When the visitor registers the existing username "bddreguser"
    Then the browser shows a duplicate username error

  @BDD-B07
  Scenario Outline: Registration validates email format in the browser
    Given the visitor is on the browser registration page
    When the visitor registers with username "bddemailuser" and email "<email>"
    Then the browser shows a registration validation error

    Examples:
      | email        |
      | bad-email    |
      | a@b          |

  @BDD-B08
  Scenario: Registration requires a username in the browser
    Given the visitor is on the browser registration page
    When the visitor submits the registration form without a username
    Then the browser flags the missing username as required
