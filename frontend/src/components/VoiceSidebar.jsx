import Toolbar from './Toolbar'

export default function VoiceSidebar({
  expanded,
  toggleExpanded,
  voices,
  selectedVoice,
  onVoiceChange,
  onDownloadVoice,
  onStart,
  onPause,
  onResume,
  onRestart,
  onOpenPdf,
  onToggleTheme,
  onToggleAI,
  zoom,
  onZoomIn,
  onZoomOut,
  isDark,
}) {
  return (
    <aside className={`voice-sidebar ${expanded ? 'expanded' : 'collapsed'}`}>
      <button className="collapse-btn" onClick={toggleExpanded}>
        {expanded ? '◀' : '▶'}
      </button>

      {expanded && (
        <div className="voice-content">
          <Toolbar
            onOpenPdf={onOpenPdf}
            onToggleTheme={onToggleTheme}
            onToggleAI={onToggleAI}
            zoom={zoom}
            onZoomIn={onZoomIn}
            onZoomOut={onZoomOut}
            isDark={isDark}
          />

          <h2>Leitura</h2>
          <button className="btn btn-primary" onClick={onStart}>Iniciar leitura</button>
          <button className="btn" onClick={onPause}>Pausar leitura</button>
          <button className="btn" onClick={onResume}>Continuar leitura</button>
          <button className="btn" onClick={onRestart}>Reiniciar leitura</button>

          <h3>Selecionar voz</h3>
          <select
            className="select"
            value={selectedVoice}
            onChange={(event) => onVoiceChange(event.target.value)}
          >
            {voices.map((voice) => (
              <option key={voice.nome} value={voice.nome}>
                {voice.nome.startsWith('browser:')
                  ? `Sistema: ${voice.nome.replace('browser:', '')}`
                  : voice.nome === 'piper_ptbr_cadu'
                    ? 'Piper PT-BR (Cadu)'
                    : voice.nome === 'pocket_tts'
                      ? 'Pocket-TTS (Kyutai)'
                      : voice.nome === 'kokoro_82m'
                        ? 'Kokoro-82M (Local)'
                          : voice.nome === 'f5_tts'
                            ? 'F5-TTS (Flow Matching)'
                            : voice.nome === 'e2_tts'
                              ? 'E2-TTS (Flow Matching)'
                  : voice.nome === 'xtts'
                    ? 'XTTS v2 (Local)'
                    : voice.nome}
              </option>
            ))}
          </select>

          {!voices.find((voice) => voice.nome === selectedVoice)?.instalado && (
            <button className="btn" onClick={() => onDownloadVoice(selectedVoice)}>
              Baixar voz
            </button>
          )}
        </div>
      )}
    </aside>
  )
}
