@authentication @browser
Feature: Authentication through a real browser

  @BDD-B01
  Scenario: A registered user logs in through the browser
    Given a registered browser user "browseruser" exists
    When the user logs in through the login page with "browseruser" and "StrongPass!2345"
    Then the browser home page shows authenticated navigation

  @BDD-B02
  Scenario Outline: Login rejects incorrect credentials in the browser
    Given a registered browser user "browseruser" exists
    When the user logs in through the login page with "<username>" and "<password>"
    Then the browser login page shows an authentication error

    Examples:
      | username   | password           |
      | browseruser | WrongPassword!2345 |
      | unknown    | StrongPass!2345    |

  @BDD-B03
  Scenario: Empty credentials are rejected in the browser
    Given a registered browser user "browseruser" exists
    When the user submits empty credentials through the login page
    Then the browser login page shows a required-field error

  @BDD-B04
  Scenario: Login data is read from the Excel workbook
    Given the Excel login dataset is available
    When the user logs in with the Excel dataset row
    Then the browser shows the result expected by the Excel dataset
