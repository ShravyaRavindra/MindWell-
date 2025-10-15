import React, {useEffect, useState} from 'react'
import { Line } from 'react-chartjs-2'
import 'chart.js/auto'


export default function Dashboard(){
    const [data, setData] = useState(null)


    useEffect(()=>{
        fetch('/insights')
        .then(r=>r.json())
        .then(d=>{
            const labels = d.recent.map(x=>new Date(x.t).toLocaleTimeString())
            const scores = d.recent.map(x=>x.score)
            setData({labels, datasets:[{label:'sentiment_score', data:scores, tension:0.4}]})
        })
        .catch(()=>{})
    },[])


    return (
        <div>
            <h3 className="text-2xl mb-4">Your Dashboard</h3>
            {data ? <Line data={data} /> : <p>Loading...</p>}
        </div>
    )
}
