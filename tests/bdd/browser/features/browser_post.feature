@blog_creation @browser
Feature: Post submission through a real browser

  @BDD-B13
  Scenario: An authenticated user creates a valid post
    Given the browser user is logged in
    When the user creates a post titled "BDD Browser Post" with content "Created by a Gherkin scenario"
    Then the browser home page shows the new post
