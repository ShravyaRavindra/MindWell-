import React from 'react'
export default function Landing({onStart}){
 return (
    <section className="text-center py-16">
     <h2 className="text-4xl font-extrabold mb-4">Understand Your Mind. Take Control of Your Well-being.</h2>
     <p className="mb-6 max-w-xl mx-auto">AI-powered insights from your life data to provide guidance, not judgment.</p>
     <button onClick={onStart} className="px-6 py-3 rounded-xl bg-indigo-600 text-white">Start Your Journey</button>
    </section>
 )
}