export async function queryOpenRouter(prompt: string) {
  const key = import.meta.env.VITE_OPENROUTER_API_KEY;
  if (!key) throw new Error('Missing VITE_OPENROUTER_API_KEY in environment');

  const body = {
    model: 'gpt-4o-mini',
    messages: [
      { role: 'user', content: prompt }
    ],
    max_tokens: 600,
  };

  const res = await fetch('https://api.openrouter.ai/v1/chat/completions', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${key}`,
    },
    body: JSON.stringify(body),
  });

  if (!res.ok) {
    const text = await res.text();
    throw new Error(`OpenRouter request failed: ${res.status} ${text}`);
  }

  const data = await res.json();
  // Attempt to extract assistant text from common schema
  const msg = data?.choices?.[0]?.message?.content ?? data?.choices?.[0]?.text ?? JSON.stringify(data);
  return String(msg);
}
