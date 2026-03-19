import { useEffect, useMemo, useRef, useState } from 'react'
import { Document, Page, pdfjs } from 'react-pdf'
import 'react-pdf/dist/Page/TextLayer.css'
import 'react-pdf/dist/Page/AnnotationLayer.css'
import pdfWorker from 'pdfjs-dist/build/pdf.worker.min.mjs?url'

pdfjs.GlobalWorkerOptions.workerSrc = pdfWorker

export default function PdfViewer({
  fileObject,
  zoom,
  onZoomIn,
  onZoomOut,
  onToggleFullscreen,
  isFullscreen,
  currentPage,
  onPageChange,
  onActionWithText,
  onPageText,
  onDebugLog,
}) {
  const [numPages, setNumPages] = useState(0)
  const [loadError, setLoadError] = useState('')
  const [pageInput, setPageInput] = useState('1')
  const [contextMenu, setContextMenu] = useState({ visible: false, x: 0, y: 0, text: '' })
  const containerRef = useRef(null)

  useEffect(() => {
    setLoadError('')
    setNumPages(0)
    setPageInput('1')
    if (fileObject) {
      onDebugLog?.(`PdfViewer recebeu arquivo: ${fileObject.name} (${fileObject.size} bytes)`)
    }
  }, [fileObject])

  useEffect(() => {
    setPageInput(String(currentPage || 1))
  }, [currentPage])

  useEffect(() => {
    if (!fileObject || loadError || numPages > 0) return

    const timer = window.setTimeout(() => {
      setLoadError('Tempo limite ao carregar PDF. Tente abrir novamente.')
      onDebugLog?.('Timeout de 12s ao carregar PDF no navegador')
    }, 12000)

    return () => window.clearTimeout(timer)
  }, [fileObject, loadError, numPages])

  const safeCurrentPage = useMemo(() => {
    if (!numPages) return 1
    if (currentPage < 1) return 1
    if (currentPage > numPages) return numPages
    return currentPage
  }, [currentPage, numPages])

  const handleContextMenu = (event) => {
    const selected = window.getSelection()?.toString().trim() || ''
    if (!selected) {
      setContextMenu({ visible: false, x: 0, y: 0, text: '' })
      return
    }

    event.preventDefault()
    setContextMenu({ visible: true, x: event.clientX, y: event.clientY, text: selected })
  }

  const goToTypedPage = () => {
    const targetPage = Number(pageInput)
    if (!Number.isFinite(targetPage)) return
    onPageChange(Math.min(numPages, Math.max(1, targetPage)))
  }

  return (
    <div className="pdf-container" ref={containerRef} onContextMenu={handleContextMenu} onClick={() => setContextMenu((m) => ({ ...m, visible: false }))}>
      {!fileObject && <div className="empty-state">Abra um PDF para iniciar a leitura</div>}

      {!!loadError && <div className="empty-state">{loadError}</div>}

      {fileObject && !loadError && (
        <Document
          key={`pdf-${fileObject.name}-${fileObject.size}-${fileObject.lastModified}`}
          file={fileObject}
          onLoadSuccess={({ numPages: total }) => {
            setLoadError('')
            setNumPages(total)
            onDebugLog?.(`PDF carregado com sucesso. Total de páginas: ${total}`)
            onPageChange(1)
          }}
          onLoadError={(error) => {
            console.error('Erro ao carregar PDF:', error)
            onDebugLog?.(`onLoadError: ${error?.message || String(error)}`)
            setLoadError('Falha ao carregar PDF. Verifique se o arquivo é válido.')
          }}
          onSourceError={(error) => {
            console.error('Erro na origem do PDF:', error)
            onDebugLog?.(`onSourceError: ${error?.message || String(error)}`)
            setLoadError('Não foi possível ler o arquivo PDF selecionado.')
          }}
          loading={<div className="empty-state">Carregando PDF...</div>}
        >
          {numPages > 0 && (
            <div className="page-controls">
              <button className="btn" onClick={onZoomOut}>- Zoom</button>
              <span>Zoom {Math.round(zoom * 100)}%</span>
              <button className="btn" onClick={onZoomIn}>+ Zoom</button>
              <button className="btn" onClick={onToggleFullscreen}>
                {isFullscreen ? 'Sair da tela cheia' : 'Expandir tela'}
              </button>
              <button className="btn" onClick={() => onPageChange(Math.max(1, safeCurrentPage - 1))}>
                Página anterior
              </button>
              <span>Página {safeCurrentPage} de {numPages}</span>
              <input
                className="page-input"
                type="number"
                min={1}
                max={numPages}
                value={pageInput}
                onChange={(event) => setPageInput(event.target.value)}
                onKeyDown={(event) => {
                  if (event.key === 'Enter') {
                    goToTypedPage()
                  }
                }}
              />
              <button
                className="btn"
                onClick={goToTypedPage}
              >
                Ir para página
              </button>
              <button className="btn" onClick={() => onPageChange(Math.min(numPages, safeCurrentPage + 1))}>
                Próxima página
              </button>
            </div>
          )}

          <div className="pdf-page-wrap">
            <Page
              pageNumber={safeCurrentPage}
              scale={zoom}
              renderTextLayer
              renderAnnotationLayer
              onGetTextSuccess={({ items }) => {
                const text = items.map((item) => item.str).join(' ')
                onPageText(safeCurrentPage, text)
              }}
            />
          </div>
        </Document>
      )}

      {contextMenu.visible && (
        <div className="context-menu" style={{ top: contextMenu.y, left: contextMenu.x }}>
          <button className="btn" onClick={() => onActionWithText('ask', contextMenu.text)}>Perguntar à IA</button>
          <button className="btn" onClick={() => onActionWithText('summarize', contextMenu.text)}>Resumir texto</button>
          <button className="btn" onClick={() => onActionWithText('explain', contextMenu.text)}>Explicar texto</button>
        </div>
      )}
    </div>
  )
}
