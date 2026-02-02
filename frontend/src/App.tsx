import './App.css'
import ScrapePanel from './components/ScrapePanel'
import ChatPanel from './components/ChatPanel'

function App() {
  return (
    <div className="app">
      <header className="app-header">
        <h1>RAG Web Scraper</h1>
        <p className="app-subtitle">Scrape any webpage and chat with its content</p>
      </header>
      <main className="app-main">
        <ScrapePanel />
        <ChatPanel />
      </main>
    </div>
  )
}

export default App
