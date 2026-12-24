import {useRef,useState} from 'react'
import {Clock3,ShoppingBag} from 'lucide-react'
type Item={category:string,ingredients?:string,discount:number,original:number,id:number,name:string,low:number,high:number,image:number,photo:string}
export default function Showcase({products,add,price,inspect}:{inspect:(p:Item)=>void,products:Item[],add:(id:number)=>void,price:(a:number,b:number)=>string}){
 const slides=[8,1,3,0].map(i=>products.find(p=>p.image===i)).filter((p):p is Item=>!!p)
 if(!slides.length&&products.length)slides.push(products[0])
 const [index,select]=useState(0)
 const start=useRef(0)
 const p=slides[index]||slides[0]
 if(!p)return null
 function art(item:Item){
 const url=item.photo||(item.image===8?'/static/doner.png':'')
 return url?<img alt="" src={url}/>:<div className="cut" style={{backgroundPosition:item.image%3*50+'% '+Math.floor(item.image/3)*50+'%'}}/>
 }
 return <main className={'stage '+(p.image===8?'cherry':'charcoal')} onTouchStart={e=>start.current=e.touches[0].clientX} onTouchEnd={e=>{const dx=e.changedTouches[0].clientX-start.current;if(Math.abs(dx)>55)select((index+(dx<0?1:-1)+slides.length)%slides.length)}}>
 <div className="poster" aria-hidden="true">AHSAN</div>
 <div className="floating" key={p.id}><button className="heroLook" aria-label={p.name+' · '+'rasmini ochish'} onClick={()=>inspect(p)}/><div>{art(p)}</div>{p.discount>0&&<span className="sale">−{p.discount}%</span>}</div>
 <div className="motto"><h1>Bu haqiqiy <br/><em>ta’m!</em></h1><span><Clock3 size={17}/>02:00 gacha ochiq</span></div>
 <div className="purchase"><div key={p.id} aria-live="polite"><h2>{p.name}</h2><strong>{p.discount>0&&<del>{price(p.original,p.original)}</del>}{price(p.low,p.high)}</strong></div>
 <button className="gold" onClick={()=>add(p.id)}><ShoppingBag size={19}/>Savatga qo‘shish</button></div>
 <div className="picker">{slides.map((it,i)=><button key={it.id} aria-label={it.name} title={it.name} aria-pressed={index===i} onClick={()=>select(i)}>{art(it)}</button>)}</div>
 </main>
}
