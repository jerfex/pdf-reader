import { useEffect, useMemo, useRef, useState } from 'react'

import AISidebar from './components/AISidebar'
import PdfViewer from './components/PdfViewer'
import VoiceSidebar from './components/VoiceSidebar'

const API_BASE = '/api'

export default function App() {
  const [pdfFileObject, setPdfFileObject] = useState(null)
  const [pdfUiError, setPdfUiError] = useState('')
  const [pdfUploading, setPdfUploading] = useState(false)
  const [pdfDebugLog, setPdfDebugLog] = useState([])
  const [isPdfLogVisible, setIsPdfLogVisible] = useState(true)
  const [sidebarExpanded, setSidebarExpanded] = useState(true)
  const [aiOpen, setAiOpen] = useState(false)
  const [backendVoices, setBackendVoices] = useState([])
  const [browserVoices, setBrowserVoices] = useState([])
  const [selectedVoice, setSelectedVoice] = useState('piper_ptbr_cadu')
  const [currentPage, setCurrentPage] = useState(1)
  const [pageTexts, setPageTexts] = useState({})
  const [zoom, setZoom] = useState(1.1)
  const [theme, setTheme] = useState('claro')
  const [messages, setMessages] = useState([])
  const [chatInput, setChatInput] = useState('')
  const [model, setModel] = useState('qwen2.5:14b-instruct-q4_K_M')
  const audioRef = useRef(null)
  const readingRequestRef = useRef(0)
  const readerRef = useRef(null)
  const [isReaderFullscreen, setIsReaderFullscreen] = useState(false)

  useEffect(() => {
    document.body.dataset.theme = theme
  }, [theme])

  useEffect(() => {
    fetchVoices()
    loadConfig()
  }, [])

  useEffect(() => {
    const loadBrowserVoices = () => {
      const available = window.speechSynthesis
        .getVoices()
        .filter((voice) => voice.lang?.toLowerCase().startsWith('pt'))
        .map((voice) => ({
          nome: `browser:${voice.name}`,
          instalado: true,
          caminho: `sistema:${voice.lang}`,
        }))

      setBrowserVoices(available)
    }

    loadBrowserVoices()
    window.speechSynthesis.onvoiceschanged = loadBrowserVoices

    return () => {
      window.speechSynthesis.onvoiceschanged = null
    }
  }, [])

  useEffect(() => {
    if (!theme) return
    fetch(`${API_BASE}/config/theme`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ theme }),
    })
  }, [theme])

  useEffect(() => {
    const onFullscreenChange = () => {
      setIsReaderFullscreen(Boolean(document.fullscreenElement))
    }

    document.addEventListener('fullscreenchange', onFullscreenChange)
    return () => document.removeEventListener('fullscreenchange', onFullscreenChange)
  }, [])

  const currentPageText = useMemo(() => pageTexts[currentPage] || '', [pageTexts, currentPage])
  const voices = useMemo(() => {
    const merged = [...backendVoices, ...browserVoices]
    return merged.sort((a, b) => {
      const aIsBrowser = a.nome.startsWith('browser:')
      const bIsBrowser = b.nome.startsWith('browser:')
      if (aIsBrowser === bIsBrowser) return a.nome.localeCompare(b.nome)
      return aIsBrowser ? 1 : -1
    })
  }, [backendVoices, browserVoices])

  useEffect(() => {
    if (!voices.length) return
    const exists = voices.some((voice) => voice.nome === selectedVoice)
    if (!exists) {
      const preferred =
        voices.find((voice) => voice.nome === 'piper_ptbr_cadu')?.nome ||
        voices.find((voice) => voice.nome === 'xtts')?.nome ||
        voices[0].nome
      setSelectedVoice(preferred)
    }
  }, [voices, selectedVoice])
  const hasPdfErrorLogs = useMemo(
    () => pdfDebugLog.some((line) => /erro|falha|onloaderror|onsourceerror|timeout/i.test(line)),
    [pdfDebugLog],
  )

  const addPdfLog = (message) => {
    const timestamp = new Date().toLocaleTimeString('pt-BR')
    const line = `[${timestamp}] ${message}`
    console.log(line)
    if (/erro|falha|onloaderror|onsourceerror|timeout|interrupted/i.test(message)) {
      setIsPdfLogVisible(true)
    }
    setPdfDebugLog((prev) => [...prev.slice(-19), line])
  }

  const fetchPageText = async (pageNumber) => {
    if (!pdfFileObject) return ''

    const response = await fetch(`${API_BASE}/pdf/page/${pageNumber}`)
    if (!response.ok) {
      addPdfLog(`Falha ao carregar texto da página ${pageNumber} (${response.status})`)
      return ''
    }

    const payload = await response.json()
    const text = payload?.texto || ''
    if (text) {
      setPageTexts((prev) => ({ ...prev, [pageNumber]: text }))
    }
    return text
  }

  const fetchVoices = async () => {
    const response = await fetch(`${API_BASE}/voices`)
    const payload = await response.json()
    setBackendVoices(payload.vozes || [])
  }

  const loadConfig = async () => {
    const response = await fetch(`${API_BASE}/config`)
    const payload = await response.json()
    setTheme(payload.theme || 'claro')
    setSelectedVoice(payload.selected_voice || 'piper_ptbr_cadu')
    setCurrentPage(payload.last_page || 1)
  }

  const openPdf = async (file) => {
    let loadedInViewer = false
    try {
      setIsPdfLogVisible(true)
      setPdfDebugLog([])
      addPdfLog(`Arquivo selecionado: ${file.name} (${file.size} bytes, tipo: ${file.type || 'desconhecido'})`)
      setPdfUiError('')
      setPdfFileObject(null)
      setCurrentPage(1)
      setTimeout(() => {
        setPdfFileObject(file)
      }, 0)
      loadedInViewer = true
      addPdfLog('Arquivo enviado para renderização local no navegador')

      setPdfUploading(true)
      const form = new FormData()
      form.append('file', file)
      const response = await fetch(`${API_BASE}/pdf/open`, {
        method: 'POST',
        body: form,
      })
      if (!response.ok) {
        const detail = await response.text()
        throw new Error(`Não foi possível abrir o PDF no backend (${response.status}): ${detail}`)
      }
      addPdfLog('Backend confirmou upload do PDF com sucesso')
      setPdfUploading(false)
    } catch (error) {
      console.error(error)
      addPdfLog(`Erro no fluxo de abertura: ${error?.message || String(error)}`)
      setPdfUploading(false)
      if (!loadedInViewer) {
        setPdfFileObject(null)
        setPdfUiError('Falha ao abrir PDF. Verifique o arquivo e tente novamente.')
        return
      }
      setPdfUiError('PDF aberto localmente, mas houve falha ao sincronizar com o backend.')
    }
  }

  const startReading = async (textOverride) => {
    const requestId = Date.now()
    readingRequestRef.current = requestId

    let text = textOverride || currentPageText
    if (!text) {
      addPdfLog(`Texto da página ${currentPage} ainda não disponível. Buscando no backend...`)
      text = await fetchPageText(currentPage)
    }
    if (!text) {
      setPdfUiError('Não há texto disponível para leitura nesta página.')
      addPdfLog(`Leitura não iniciada: página ${currentPage} sem texto extraível`)
      return
    }

    if (selectedVoice.startsWith('browser:')) {
      try {
        const voiceName = selectedVoice.replace('browser:', '')
        const voicesList = window.speechSynthesis.getVoices()
        const matchedVoice = voicesList.find((voice) => voice.name === voiceName)

        window.speechSynthesis.cancel()
        const utterance = new SpeechSynthesisUtterance(text)
        utterance.lang = 'pt-BR'
        utterance.rate = 1
        utterance.pitch = 1
        if (matchedVoice) utterance.voice = matchedVoice

        utterance.onstart = () => {
          setPdfUiError('')
          addPdfLog(`Leitura iniciada com voz do sistema: ${voiceName}`)
        }
        utterance.onerror = (event) => {
          const speechError = String(event.error || '').toLowerCase()
          if (speechError.includes('interrupted') || speechError.includes('canceled')) {
            addPdfLog('Requisição de leitura substituída por uma nova tentativa')
            return
          }

          addPdfLog(`Falha na voz do sistema: ${event.error || 'erro desconhecido'}`)
          setPdfUiError('Não foi possível iniciar o áudio de leitura.')
        }

        window.speechSynthesis.speak(utterance)
      } catch (error) {
        addPdfLog(`Falha ao usar voz do sistema: ${error?.message || String(error)}`)
        setPdfUiError('Não foi possível iniciar o áudio de leitura.')
      }
      return
    }

    const previousAudio = audioRef.current
    const audio = new Audio()
    audioRef.current = audio
    window.speechSynthesis.cancel()

    if (previousAudio) {
      try {
        previousAudio.pause()
        previousAudio.src = ''
      } catch {
        // no-op
      }
    }

    const url = `${API_BASE}/tts/stream?voice=${encodeURIComponent(selectedVoice)}&text=${encodeURIComponent(text)}`
    audio.src = url

    try {
      await audio.play()
      if (readingRequestRef.current !== requestId) {
        return
      }
      setPdfUiError('')
      addPdfLog(`Leitura iniciada com sucesso na página ${currentPage}`)
    } catch (error) {
      if (readingRequestRef.current !== requestId) {
        return
      }

      const message = error?.message || String(error)
      if (/interrupted by a new load request|interrupted by a call to pause\(\)/i.test(message)) {
        addPdfLog('Requisição de leitura substituída por uma nova tentativa')
        return
      }

      addPdfLog(`Falha ao iniciar áudio: ${error?.message || String(error)}`)
      setPdfUiError('Não foi possível iniciar o áudio de leitura.')
    }
  }

  const pauseReading = async () => {
    if (selectedVoice.startsWith('browser:')) {
      window.speechSynthesis.pause()
      return
    }

    await fetch(`${API_BASE}/tts/pause`, { method: 'POST' })
    audioRef.current?.pause()
  }

  const resumeReading = async () => {
    if (selectedVoice.startsWith('browser:')) {
      window.speechSynthesis.resume()
      return
    }

    await fetch(`${API_BASE}/tts/resume`, { method: 'POST' })
    await audioRef.current?.play()
  }

  const restartReading = async () => {
    if (selectedVoice.startsWith('browser:')) {
      window.speechSynthesis.cancel()
      await startReading()
      return
    }

    await fetch(`${API_BASE}/tts/stop`, { method: 'POST' })
    if (audioRef.current) {
      audioRef.current.pause()
      audioRef.current.currentTime = 0
    }
    await startReading()
  }

  const downloadVoice = async (voiceName) => {
    if (voiceName.startsWith('browser:')) return

    await fetch(`${API_BASE}/voices/download`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ voice_name: voiceName }),
    })
    await fetchVoices()
  }

  const sendAI = async (endpoint, text, userMessageLabel) => {
    if (!text) return

    setAiOpen(true)
    setMessages((prev) => [...prev, { role: 'user', content: userMessageLabel || text }])

    const response = await fetch(`${API_BASE}/llm/${endpoint}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, model }),
    })

    const payload = await response.json()
    setMessages((prev) => [...prev, { role: 'assistant', content: payload.resposta || 'Sem resposta' }])
  }

  const handleTextAction = async (action, text) => {
    if (action === 'ask') await sendAI('ask', text, `Pergunta sobre seleção: ${text}`)
    if (action === 'summarize') await sendAI('summarize', text, `Resumir seleção: ${text}`)
    if (action === 'explain') await sendAI('explain', text, `Explicar seleção: ${text}`)
  }

  const toggleReaderFullscreen = async () => {
    try {
      if (document.fullscreenElement) {
        await document.exitFullscreen()
      } else if (readerRef.current) {
        await readerRef.current.requestFullscreen()
      }
    } catch (error) {
      addPdfLog(`Falha ao alternar tela cheia: ${error?.message || String(error)}`)
    }
  }

  return (
    <div className="app-shell">
      <VoiceSidebar
        expanded={sidebarExpanded}
        toggleExpanded={() => setSidebarExpanded((s) => !s)}
        voices={voices}
        selectedVoice={selectedVoice}
        onVoiceChange={setSelectedVoice}
        onDownloadVoice={downloadVoice}
        onStart={() => startReading()}
        onPause={pauseReading}
        onResume={resumeReading}
        onRestart={restartReading}
        onOpenPdf={openPdf}
        onToggleTheme={() => setTheme((t) => (t === 'claro' ? 'escuro' : 'claro'))}
        onToggleAI={() => setAiOpen(true)}
        zoom={zoom}
        onZoomIn={() => setZoom((z) => Math.min(z + 0.1, 3))}
        onZoomOut={() => setZoom((z) => Math.max(z - 0.1, 0.6))}
        isDark={theme === 'escuro'}
      />

      <main className="main-reader" ref={readerRef}>
        {pdfUploading && <div className="status-banner">Sincronizando PDF...</div>}
        {pdfUiError && <div className="status-banner error">{pdfUiError}</div>}
        {(pdfUiError || hasPdfErrorLogs) && pdfDebugLog.length > 0 && isPdfLogVisible && (
          <div className="status-banner log">
            <div className="log-header">
              <strong>Log de PDF</strong>
              <button className="btn log-close" onClick={() => setIsPdfLogVisible(false)}>Fechar log</button>
            </div>
            <pre>{pdfDebugLog.join('\n')}</pre>
          </div>
        )}
        <PdfViewer
          fileObject={pdfFileObject}
          zoom={zoom}
          onZoomIn={() => setZoom((z) => Math.min(z + 0.1, 3))}
          onZoomOut={() => setZoom((z) => Math.max(z - 0.1, 0.6))}
          onToggleFullscreen={toggleReaderFullscreen}
          isFullscreen={isReaderFullscreen}
          currentPage={currentPage}
          onPageChange={async (pageNumber) => {
            setCurrentPage(pageNumber)
            await fetchPageText(pageNumber)
          }}
          onDebugLog={addPdfLog}
          onActionWithText={handleTextAction}
          onPageText={(pageNumber, text) => {
            setPageTexts((prev) => ({ ...prev, [pageNumber]: text }))
          }}
        />
      </main>

      {!aiOpen && (
        <button className="ai-toggle" onClick={() => setAiOpen(true)}>
          Assistente IA
        </button>
      )}

      <AISidebar
        open={aiOpen}
        messages={messages}
        model={model}
        onModelChange={setModel}
        onClose={() => setAiOpen(false)}
        input={chatInput}
        setInput={setChatInput}
        onAsk={async () => {
          await sendAI('ask', chatInput)
          setChatInput('')
        }}
      />
    </div>
  )
}
