export default function AISidebar({
  open,
  messages,
  model,
  onModelChange,
  onClose,
  input,
  setInput,
  onAsk,
}) {
  return (
    <aside className={`ai-sidebar ${open ? 'open' : ''}`}>
      <div className="ai-header">
        <h2>Assistente IA</h2>
        <button className="btn" onClick={onClose}>Fechar</button>
      </div>

      <div className="ai-model-row">
        <label htmlFor="modelo-ia">Modelo</label>
        <select id="modelo-ia" className="select" value={model} onChange={(event) => onModelChange(event.target.value)}>
          <option value="qwen2.5:14b-instruct-q4_K_M">qwen2.5:14b-instruct-q4_K_M</option>
          <option value="qwen2.5:14b">qwen2.5:14b</option>
        </select>
      </div>

      <div className="ai-messages">
        {messages.map((message, idx) => (
          <div key={idx} className={`message ${message.role}`}>
            <strong>{message.role === 'user' ? 'Você' : 'IA'}:</strong>
            <p>{message.content}</p>
          </div>
        ))}
      </div>

      <div className="ai-input">
        <textarea
          value={input}
          onChange={(event) => setInput(event.target.value)}
          placeholder="Digite sua pergunta..."
        />
        <button className="btn btn-primary" onClick={onAsk}>Perguntar à IA</button>
      </div>
    </aside>
  )
}
