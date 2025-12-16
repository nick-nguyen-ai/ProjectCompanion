import dotenv from 'dotenv';
dotenv.config();

const LM_STUDIO_URL = process.env.LM_STUDIO_URL || 'http://127.0.0.1:1234';
const MODEL_NAME = process.env.MODEL_NAME || 'google/gemma-3-27b:2';

interface ChatMessage {
  role: 'user' | 'assistant' | 'system';
  content: string;
}

interface ChatCompletionRequest {
  model: string;
  messages: ChatMessage[];
  stream?: boolean;
  temperature?: number;
  max_tokens?: number;
}

async function testLMStudio() {
  console.log('🚀 Testing LM Studio API Connection\n');
  console.log('Configuration:');
  console.log(`  URL: ${LM_STUDIO_URL}`);
  console.log(`  Model: ${MODEL_NAME}\n`);

  const testMessage = process.argv[2] || 'Hello! Can you help me?';
  
  const requestBody: ChatCompletionRequest = {
    model: MODEL_NAME,
    messages: [
      {
        role: 'user',
        content: testMessage
      }
    ],
    stream: false,
    temperature: 0.7,
    max_tokens: 500
  };

  try {
    console.log('📤 Sending request...');
    console.log(`   Message: "${testMessage}"\n`);

    const startTime = Date.now();
    
    const response = await fetch(`${LM_STUDIO_URL}/v1/chat/completions`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(requestBody),
    });

    const endTime = Date.now();
    const duration = endTime - startTime;

    console.log(`📥 Response received (${duration}ms)`);
    console.log(`   Status: ${response.status} ${response.statusText}\n`);

    if (!response.ok) {
      const errorText = await response.text();
      console.error('❌ Error Response:');
      console.error(errorText);
      return;
    }

    const data = await response.json();
    
    console.log('✅ Success! Response data:');
    console.log(JSON.stringify(data, null, 2));
    
    if (data.choices && data.choices.length > 0) {
      const assistantMessage = data.choices[0].message?.content;
      if (assistantMessage) {
        console.log('\n💬 Assistant Response:');
        console.log('─'.repeat(60));
        console.log(assistantMessage);
        console.log('─'.repeat(60));
      }
    }

    if (data.usage) {
      console.log('\n📊 Token Usage:');
      console.log(`   Prompt tokens: ${data.usage.prompt_tokens}`);
      console.log(`   Completion tokens: ${data.usage.completion_tokens}`);
      console.log(`   Total tokens: ${data.usage.total_tokens}`);
    }

  } catch (error: any) {
    console.error('\n❌ Error occurred:');
    console.error(error.message);
    
    if (error.code === 'ECONNREFUSED') {
      console.error('\n💡 Make sure LM Studio server is running!');
      console.error(`   Expected URL: ${LM_STUDIO_URL}`);
    }
  }
}

// Test connection first
async function testConnection() {
  try {
    console.log('🔍 Testing server connection...\n');
    const response = await fetch(`${LM_STUDIO_URL}/v1/models`);
    
    if (response.ok) {
      const models = await response.json();
      console.log('✅ Server is reachable!');
      console.log(`   Available models: ${models.data?.length || 0}\n`);
      
      if (models.data && models.data.length > 0) {
        console.log('📋 Available models:');
        models.data.forEach((model: any, index: number) => {
          const marker = model.id === MODEL_NAME ? ' ⭐ (configured)' : '';
          console.log(`   ${index + 1}. ${model.id}${marker}`);
        });
        console.log('');
      }
    } else {
      console.log(`⚠️  Server responded with status: ${response.status}`);
    }
  } catch (error: any) {
    console.error('❌ Cannot connect to LM Studio server');
    console.error(`   Error: ${error.message}`);
    console.error(`   URL: ${LM_STUDIO_URL}`);
    console.error('\n💡 Make sure:');
    console.error('   1. LM Studio is running');
    console.error('   2. Server is started (Server tab → Start Server)');
    console.error('   3. Port matches (default: 1234)');
    process.exit(1);
  }
}

async function main() {
  await testConnection();
  await testLMStudio();
}

main().catch(console.error);

