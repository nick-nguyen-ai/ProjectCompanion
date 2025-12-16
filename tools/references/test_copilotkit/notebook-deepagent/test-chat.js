const { chromium } = require('playwright');

async function testChat() {
  console.log('Starting Playwright test...');

  // Launch browser
  const browser = await chromium.launch({ headless: false });
  const context = await browser.newContext();
  const page = await context.newPage();

  // Listen to console messages
  page.on('console', msg => {
    if (msg.type() === 'error') {
      console.log('Browser Console Error:', msg.text());
    }
  });

  // Listen to network requests
  page.on('response', async response => {
    if (response.url().includes('localhost:8000')) {
      console.log(`Backend Request: ${response.url()}`);
      console.log(`Status: ${response.status()}`);
      try {
        const body = await response.text();
        console.log(`Response: ${body.substring(0, 200)}...`);
      } catch (e) {
        console.log('Could not read response body');
      }
    }
  });

  try {
    // Navigate to the app
    console.log('Navigating to http://localhost:3001...');
    await page.goto('http://localhost:3001', { waitUntil: 'networkidle' });
    console.log('Page loaded successfully');

    // Wait a bit for the page to fully render
    await page.waitForTimeout(3000);

    // Take a screenshot
    await page.screenshot({ path: 'd:/AI projects/Testing/ProjectCompanion/tools/references/test_copilotkit/notebook-deepagent/screenshot-1-initial.png' });
    console.log('Screenshot 1 saved: Initial page state');

    // Find the chat input - try multiple selectors
    console.log('\nLooking for chat input...');

    let chatInput = null;
    const selectors = [
      'textarea[placeholder*="message"]',
      'input[placeholder*="message"]',
      'textarea',
      '[role="textbox"]',
      '[contenteditable="true"]'
    ];

    for (const selector of selectors) {
      try {
        const element = await page.locator(selector).first();
        if (await element.count() > 0) {
          chatInput = element;
          console.log(`Found chat input with selector: ${selector}`);
          break;
        }
      } catch (e) {
        // Continue to next selector
      }
    }

    if (!chatInput) {
      console.error('Could not find chat input');
      await page.screenshot({ path: 'd:/AI projects/Testing/ProjectCompanion/tools/references/test_copilotkit/notebook-deepagent/screenshot-2-no-input.png' });
      return;
    }

    // Type a message
    console.log('\nTyping message...');
    await chatInput.fill('Hello, can you help me?');
    await page.waitForTimeout(500);

    await page.screenshot({ path: 'd:/AI projects/Testing/ProjectCompanion/tools/references/test_copilotkit/notebook-deepagent/screenshot-3-typed.png' });
    console.log('Screenshot 2 saved: After typing');

    // Press Enter or click Send button
    console.log('Submitting message...');
    await chatInput.press('Enter');

    // Wait for response (max 30 seconds)
    console.log('Waiting for response...');
    await page.waitForTimeout(5000);

    await page.screenshot({ path: 'd:/AI projects/Testing/ProjectCompanion/tools/references/test_copilotkit/notebook-deepagent/screenshot-4-after-submit.png' });
    console.log('Screenshot 3 saved: After submitting');

    // Check for response messages
    const messages = await page.locator('[role="log"], .message, .chat-message').all();
    console.log(`\nFound ${messages.length} message elements`);

    // Get all text content
    const pageText = await page.textContent('body');
    console.log('\nPage content includes:');
    console.log(pageText.substring(0, 500));

    // Wait a bit more to see if response comes
    console.log('\nWaiting 10 more seconds for potential response...');
    await page.waitForTimeout(10000);

    await page.screenshot({ path: 'd:/AI projects/Testing/ProjectCompanion/tools/references/test_copilotkit/notebook-deepagent/screenshot-5-final.png' });
    console.log('Screenshot 4 saved: Final state');

    console.log('\nTest completed. Check screenshots in the notebook-deepagent directory.');

  } catch (error) {
    console.error('Error during test:', error);
    await page.screenshot({ path: 'd:/AI projects/Testing/ProjectCompanion/tools/references/test_copilotkit/notebook-deepagent/screenshot-error.png' });
  } finally {
    await browser.close();
  }
}

testChat().catch(console.error);
