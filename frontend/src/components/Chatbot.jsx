import React, {useState} from 'react'
export default function Chatbot(){
    const [messages, setMessages] = useState([])
    const [text, setText] = useState('')


    async function send(){
        if(!text) return
        const user = {from:'user', text}
        setMessages(m=>[...m,user])
        setText('')
        const res = await fetch('/chat', {
            method:'POST', 
            headers:{'content-type':'application/json'}, 
            body:JSON.stringify({message:text})
        })
        const j = await res.json()
        setMessages(m=>[...m,{from:'bot', text:j.reply}])
    }


    return (
        <div className="max-w-xl">
            <div className="border rounded p-4 min-h-[200px]">
                {messages.map((m,i)=>(
                    <div key={i} className={`mb-2 ${m.from==='user'?'text-right':''}`}>
                        <div className="inline-block p-2 rounded bg-gray-100">
                            {m.text}
                        </div>
                    </div>
                ))}
            </div>
            <div className="flex mt-3">
                <input 
                    value={text} 
                    onChange={e=>setText(e.target.value)} 
                    className="flex-1 p-2 border rounded" 
                />
                <button 
                    onClick={send} 
                    className="ml-2 px-4 rounded bg-indigo-600 text-white"
                >
                    Send
                </button>
            </div>
        </div>
    )
}
