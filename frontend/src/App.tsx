import LandingPage from "./Pages/LandingPage"
import { Routes,Route } from "react-router-dom"
import ChatbotUI from "./Pages/Chatbot"

function App() {
  return (
    <Routes>
      <Route path= "/" element = {<LandingPage/>}  />
      <Route path= "/chat" element = {<ChatbotUI/>}  />
    </Routes>
  )
}

export default App
