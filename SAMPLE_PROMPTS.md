# AI Testing Agent - Sample Prompts

## Test Case Generation

### UI Testing
```
Generate 15 comprehensive test cases for a login page with the following features:
- Email input field
- Password input field
- "Remember me" checkbox
- "Forgot password" link
- "Sign in" button
- "Sign up" link

Include positive, negative, and edge cases.
```

### API Testing
```
Generate test cases for a REST API endpoint:
POST /api/users
Request body: { "name": string, "email": string, "age": number }
Response: 201 Created with user object

Include validation, error handling, and edge cases.
```

### E2E Testing
```
Generate end-to-end test cases for an e-commerce checkout flow:
1. Add items to cart
2. Proceed to checkout
3. Enter shipping information
4. Select payment method
5. Review order
6. Place order

Cover happy path, error scenarios, and edge cases.
```

## Automation Script Generation

### Selenium (Python)
```
Create a Selenium Python script to automate the following scenario:
1. Navigate to https://example.com/login
2. Enter username "testuser@example.com"
3. Enter password "Test@123"
4. Click login button
5. Verify successful login by checking for "Dashboard" text
6. Logout

Use Page Object Model pattern and include proper waits.
```

### Playwright
```
Generate a Playwright test suite for user registration:
1. Navigate to registration page
2. Fill in: First Name, Last Name, Email, Password, Confirm Password
3. Accept terms and conditions
4. Submit form
5. Verify success message
6. Check email confirmation sent

Include error handling and assertions.
```

### Cypress
```
Create Cypress tests for a todo application:
- Add new todo item
- Mark todo as complete
- Edit todo item
- Delete todo item
- Filter todos (All, Active, Completed)

Use Cypress best practices and custom commands.
```

### API Automation (PyTest)
```
Generate PyTest API tests for a user management API:
- POST /users (create user)
- GET /users/:id (get user)
- PUT /users/:id (update user)
- DELETE /users/:id (delete user)

Include request validation, response validation, and status code checks.
```

## Bug Report Generation

```
Draft a detailed bug report for the following issue:

When attempting to process a payment with a credit card that has expired,
the system shows a generic "Payment failed" message instead of specifically
indicating that the card has expired. This happens on the checkout page
after clicking "Place Order".

Environment: Production, Chrome 120, Windows 11
Expected: Clear message "Your credit card has expired. Please use a valid card."
Actual: Generic "Payment failed. Please try again."
```

## Test Data Generation

```
Generate realistic test data for 20 users with the following fields:
- First Name
- Last Name
- Email (valid format)
- Phone Number (US format)
- Date of Birth (age 18-65)
- Address (Street, City, State, ZIP)
- Account Type (Free, Premium, Enterprise)

Export in JSON format.
```

## Test Scenarios

```
Create test scenarios for a file upload feature that:
- Accepts PDF, DOCX, and TXT files
- Maximum file size: 10MB
- Validates file content
- Shows upload progress
- Displays success/error messages

Include boundary testing and error scenarios.
```

## Regression Test Suite

```
Generate a regression test suite for a shopping cart feature covering:
- Add/remove items
- Update quantities
- Apply discount codes
- Calculate totals
- Persist cart across sessions
- Handle out-of-stock items

Prioritize by risk and impact.
```

## Performance Test Cases

```
Create performance test cases for a search API:
- Response time under normal load (100 users)
- Response time under peak load (1000 users)
- Database query performance
- Caching effectiveness
- Rate limiting behavior

Include acceptance criteria and metrics.
```

## Security Test Cases

```
Generate security test cases for a user authentication system:
- SQL injection attempts
- XSS attacks
- CSRF protection
- Session management
- Password strength validation
- Brute force protection
- Account lockout mechanism

Include OWASP Top 10 considerations.
```
