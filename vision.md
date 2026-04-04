I hear you—you’re doing

**one machine, one model, but multi-agent** for the specialized "secret" logic. My bad for drifting into "model swapping" when you're likely talking about **Persona Switching** or **Tool-Based Agents** within the same VRAM footprint. 

Since you're building in the `pi-mono` ecosystem, here is how you do "Highly Capable" with **one model** acting as multiple specialized peers: 

1\. The "Single-Model Peer" Architecture 

In `pi-mono`, an "Agent" isn't a separate process or model; it's a **System Prompt + a Toolset**. 

- **The Orchestrator:** Uses a high-level system prompt to "think" and delegate.
- **The Peers:** Are just specific **Tool calls** that trigger a context-switch.

2\. The "No-Bloat" Implementation 

Instead of complex frameworks, use the `pi-agent-core` to create a **Recursive Loop**. 

1. **Define your Peers in Markdown:** Create a `peers/` folder with files like `RefactorPeer.md` and `SecurityPeer.md`.
2. **The "Delegate" Tool:** Give your main agent a tool (e.g., `ask_specialist(name, query)`).
3. **The Logic:** When that tool is called, your script creates a **new** `AgentSession` using the *exact same model* but with the specialized Markdown as the system prompt.

3\. Why this works for Low VRAM 

- **Context Isolation:** By spinning up a "sub-session" for a specific peer, you don't pollute the main conversation's context window. This keeps your KV cache small and prevents the model from getting "confused" by too much history.
- **Same Model, Different Brain:** Since it’s the same model, it’s already loaded in VRAM. There is zero "swap" time.

4\. How to build it in your custom project 

Since you're using the SDK outside the monorepo: 

typescript

```
async function askSpecialist(peerName: string, task: string) {
  // 1. Read the specialized markdown file from your 'peers/' folder
  const systemPrompt = await fs.readFile(\`./peers/${peerName}.md\`, 'utf-8');
  
  // 2. Create a temporary session with the SAME model instance
  const { session } = await createAgentSession({
    model: myAlreadyLoadedModel, 
    systemPrompt: systemPrompt,
    tools: getToolsForPeer(peerName) // Only give it the tools it needs
  });

  // 3. Return the result to the "Master" agent
  return await session.prompt(task);
}
```

Use code with caution.

Copied to clipboard

The "Secret" Bit You Actually Use 

The `pi-mono` stack makes this easy because `AgentSession` is lightweight. You can nest them like Russian dolls. The "Main Agent" thinks it's talking to a peer, but it's really just you rerunning the model with a fresh, tiny context window and a specific "Security Expert" hat on. 

Does that match the **specialized agent** structure you're aiming for, or are you looking for a more **parallel execution** setup (which would definitely toast your VRAM)? 