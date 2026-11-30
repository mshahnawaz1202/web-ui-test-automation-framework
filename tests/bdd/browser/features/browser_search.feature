@blog_viewing @browser
Feature: Blog search through a real browser

  @BDD-B09
  Scenario: A valid search shows matching posts
    Given posts exist for browser searching
    When the visitor searches for "Automation"
    Then the browser shows one matching article

  @BDD-B10
  Scenario: A search with no matches shows the empty state
    Given posts exist for browser searching
    When the visitor searches for "no-such-post"
    Then the browser shows the no-results message

  @BDD-B11
  Scenario: An empty search shows all posts
    Given posts exist for browser searching
    When the visitor searches for an empty term
    Then the browser shows all posts

  @BDD-B12
  Scenario: An overlong search term is rejected
    Given posts exist for browser searching
    When the visitor searches with an overlong term
    Then the browser shows a search validation error
