export default function Toolbar({
  onOpenPdf,
  onToggleTheme,
  onToggleAI,
  zoom,
  onZoomIn,
  onZoomOut,
  isDark,
}) {
  return (
    <div className="toolbar">
      <label className="btn">
        Abrir PDF
        <input
          type="file"
          accept="application/pdf"
          style={{ display: 'none' }}
          onChange={(event) => {
            const file = event.target.files?.[0]
            if (file) {
              onOpenPdf(file)
              event.target.value = ''
            }
          }}
        />
      </label>
      <button className="btn" onClick={onZoomOut}>- Zoom</button>
      <span className="zoom-label">{Math.round(zoom * 100)}%</span>
      <button className="btn" onClick={onZoomIn}>+ Zoom</button>
      <button className="btn" onClick={onToggleAI}>Assistente IA</button>
      <button className="btn" onClick={onToggleTheme}>{isDark ? 'Tema Claro' : 'Tema Escuro'}</button>
    </div>
  )
}
