# Functional Requirements

this requirements to manage members in the gym.




SE430 · Iron Core Gym Membership Management System

The 22 features below retain their agreed identifiers. Both roles use the same **Login** page. “Administrator” refers to a staff account with access to the application’s Admin Dashboard. Plan price changes require permission to edit membership plans in Django Admin.

```gherkin
Feature: FR-01 Register New Member
  Scenario: Register a member and create an initial membership
    Given an administrator is signed in
    When the administrator submits a valid full name, email, phone number, age, and membership plan
    Then the system creates a member profile with a unique member ID and a linked login account
    And an initial membership is recorded for the selected plan
```

```gherkin
Feature: FR-02 Validate Member Name
  Scenario: Validate the full name during registration or editing
    Given an administrator is registering or editing a member
    When the administrator submits the full name
    Then the system accepts the name only if it contains from 3 through 100 characters after trimming surrounding whitespace
    And a name that fails validation prevents the record from being saved
```

```gherkin
Feature: FR-03 Validate Member Age
  Scenario: Validate the age during registration or editing
    Given an administrator is registering or editing a member
    When the administrator submits the member's age
    Then the system accepts an integer age from 16 through 80 inclusive
    And a missing, fractional, or out-of-range age prevents the record from being saved
```

```gherkin
Feature: FR-04 Validate Phone Number
  Scenario: Validate a Jordanian mobile number
    Given an administrator is registering or editing a member
    When the administrator submits a phone number
    Then the system accepts it only if it has exactly 10 digits and starts with 077, 078, or 079
    And an invalid number prevents the record from being saved
```

```gherkin
Feature: FR-05 Validate Email Address
  Scenario: Validate an email address during registration or editing
    Given an administrator is registering or editing a member
    When the administrator submits an email address
    Then the system checks the email format and accepts no more than 100 characters
    And an invalid address prevents the record from being saved
```

```gherkin
Feature: FR-06 Prevent Duplicate Registration
  Scenario: Reject an email already assigned to another account
    Given an existing account uses "member@example.com"
    When an administrator submits "MEMBER@EXAMPLE.COM" for a new member or a different member
    Then the system rejects the email as a duplicate
    And the existing account remains unchanged
```

```gherkin
Feature: FR-07 Generate Temporary Password
  Scenario: Issue a temporary password when a member is registered
    Given an administrator submits valid details for a new member
    When the system creates the login account
    Then it generates a securely randomized temporary password of exactly 8 characters
    And the password contains at least one uppercase letter, one lowercase letter, one digit, and one special character
    And the password contains no whitespace
    And the system stores the password as a Django hash
    And the registration confirmation displays the temporary password with a Copy Password button
    And returning to the member details page does not display the temporary password
```

```gherkin
Feature: FR-08 Change Temporary Password
  Scenario: Require a new password before the member can continue
    Given a member signs in with a temporary password
    When the member tries to open the Member Dashboard or membership history
    Then the system sends the member to Change Password

  Scenario: Save a valid replacement password
    Given a member is on Change Password
    When the member supplies the correct current password and confirms a different password
    Then the system accepts the new password only if it contains 8 through 16 characters
    And it contains at least one uppercase letter, one lowercase letter, one digit, and one special character
    And it contains no whitespace
    And the system stores the new password as a hash
    And the member can proceed to the Member Dashboard

  Scenario: Reject an invalid replacement password
    Given a member is on Change Password
    When the member submits a password that violates the password rules
    Then the system displays a validation error
    And the current password remains unchanged.
```

```gherkin
Feature: FR-9 User Login
  Scenario: Direct a signed-in user to the correct dashboard
    Given an administrator or a member with an established password is on Login
    When the user submits a valid email of no more than 100 characters and a valid password
    Then an administrator is redirected to the Admin Dashboard
    And a member is redirected to the Member Dashboard
    And the user can access only pages and data authorized for their role

  Scenario: End the authenticated session
    Given a user is signed in
    When the user selects Logout
    Then the system ends the session and returns the user to the home page
```

```gherkin
Feature: FR-10 Limit Failed Login Attempts
  Scenario: Lock sign-in after five consecutive failures
    Given four consecutive failed sign-ins have been recorded for an email address through the application's Login page
    When another password attempt fails for that email address
    Then sign-in through the application's Login page is locked for 15 minutes
    And the system refuses further sign-ins for that email address through the same page during the lockout

  Scenario: Reset the failed-attempt count after a successful sign-in
    Given an email address has recorded failed attempts and is eligible to sign in
    When the user signs in successfully through the application's Login page
    Then the failed-attempt count is reset
```    

```gherkin
Feature: FR-11 Reset Member Password
  Scenario: Reset a member's password from the member details page
    Given an administrator has opened a member's password reset confirmation
    When the administrator confirms the reset
    Then the previous password is invalidated
    And the system generates a securely randomized temporary password of exactly 8 characters
    And the password contains at least one uppercase letter, one lowercase letter, one digit, and one special character
    And the password contains no whitespace
    And the system displays the temporary password with a Copy Password button in the reset response
    And the member must change the temporary password after the next successful sign-in
```

```gherkin
Feature: FR-12 Select Membership Plan
  The plans stored in the database are Monthly (1 month, initially 20 JOD),
  Quarterly (3 months, initially 55 JOD), Semi-Annual (6 months, initially
  100 JOD), and Annual (12 months, initially 180 JOD).

  Scenario: Use the selected plan's duration and current price
    Given an administrator is registering a member or renewing a membership
    When the administrator selects a stored plan and saves
    Then the system uses the selected plan's duration and current database price for the new membership period

  Scenario: Update a plan's price
    Given a user has permission to change membership plans in Django Admin
    When the user changes a plan's price
    Then subsequently created periods use the updated price
    And previously recorded periods retain their prices
```

```gherkin
Feature: FR-13 Calculate Membership Expiration Date
  Scenario: Calculate the expiration of a membership period
    Given a membership period has a start date and a plan with a duration in months
    When the system calculates its expiration date
    Then it adds the plan's duration in calendar months to the start date
    And it uses the last day of the destination month if the original day does not exist in that month
```

```gherkin
Feature: FR-14 Determine Membership Status
  Scenario: Select the membership period that is effective today
    Given a member has historical, active, or scheduled membership periods
    When the system displays the member's current plan and status
    Then a period is Active only from its start date up to but not including its expiration date
    And a scheduled future period is not displayed as the current period before its start date
    And when no period is active, the most recently expired period is displayed with Expired status
```

```gherkin
Feature: FR-15 Calculate Remaining Membership Days
  Scenario: Calculate remaining calendar days
    Given a member has a current membership period
    When the system calculates the remaining days
    Then the result is the calendar-day difference between the expiration date and today when the expiration date is in the future
    And the result is zero on or after the expiration date
```

```gherkin
Feature: FR-16 Renew Membership
  Scenario: Renew an active membership
    Given a member's current period expires after today
    And no later renewal period is already scheduled
    When an administrator renews the membership with the same plan or a different stored plan
    Then the new period starts on the previous expiration date
    And its expiration date is calculated from that start date using the selected plan duration
    And the current period remains displayed until it expires
    And the previous period remains in the member's history with its original plan, dates, and price

  Scenario: Renew an active membership more than once before expiration
    Given a member has an active period and one or more scheduled renewal periods
    When an administrator renews the membership again
    Then the new period starts when the last scheduled period expires
    And none of the member's membership periods overlap

  Scenario: Renew an expired membership
    Given none of a member's periods is active or scheduled after today
    When an administrator renews the membership with a stored plan
    Then the new period starts today and becomes active immediately
    And its expiration date is calculated from today using the selected plan duration
    And the new period records the selected plan's current price

   Scenario: Change plans during an early renewal
    Given a member has an active Monthly period
    And no later renewal period is already scheduled
    When an administrator renews the membership with the Annual plan before the Monthly period expires
    Then the Monthly plan remains displayed through its active period
    And the Annual plan is scheduled to start on the Monthly period's expiration date
    And the Annual plan becomes the displayed current plan automatically on its start date
```

```gherkin
Feature: FR-17 Update Member Information
  Scenario: Edit a member's personal information
    Given an administrator has opened an existing member's edit form
    When the administrator saves valid changes to the full name, email, phone number, or age
    Then the member's personal information is updated
    And an email change also updates the linked login email
    And the membership periods and plans remain unchanged
```

```gherkin
Feature: FR-18 Search Members
  Scenario: Find members by a matching name, member ID, or phone number
    Given an administrator is viewing the member directory
    When the administrator enters a search term that matches all or part of a name, member ID, or phone number
    Then the directory shows members whose details contain the term
```

```gherkin
Feature: FR-19 Filter Members
  Scenario: Filter the directory and navigate the results
    Given an administrator is viewing the member directory
    When the administrator selects a plan, a status, or both
    Then the directory uses the membership period effective on the current date for each member
    And scheduled future periods do not affect the plan or Active status filters before they start
    And the directory shows members whose displayed memberships match the selected filters
    And each results page contains at most 10 members
    And the search term and selected filters carry over between pages
```

```gherkin
Feature: FR-20 Display Dashboard Statistics
  Scenario: Show member and membership counts
    Given the database contains registered members and dated membership periods
    When an administrator opens the Admin Dashboard
    Then the dashboard shows the total registered members, the count with active memberships, and the count with expired memberships
    And a member is counted as Active only when a membership period includes the current date
    And the counts reflect the entire directory regardless of the active search or filters
```

```gherkin
Feature: FR-21 Display Membership History
  Scenario: Show a member's initial and renewed membership periods
    Given a member has an initial period and one or more renewals
    When the member opens their own history or an administrator opens that member's history
    Then the system shows the periods with the latest start date first
    And each period displays its plan, start date, expiration date, and recorded price
    And future periods are identified as Scheduled rather than Current
    And the recorded price remains the same when the current plan price changes
```

```gherkin
Feature: FR-22 Display In-App Membership Expiration Notifications
  Scenario: Show a membership notification to the member
    Given a member has a membership period effective on the current date or a most recently expired period
    When the member opens the Member Dashboard
    Then the dashboard shows a green active notice when more than 3 days remain
    And it shows an orange expiration warning when 1 to 3 days remain
    And it shows a red expired notice when no days remain
    And remaining days never displays a negative number

  Scenario: Show upcoming expirations to administrators
    Given members have membership periods effective on the current date with different expiration dates
    When an administrator opens the Admin Dashboard
    Then Expiring Soon lists members with 1 through 3 calendar days remaining
    And scheduled future periods do not replace the active periods in the list
```
