import {useState} from 'react'
import {Clock3,Phone,MapPin,Truck,Hamburger,Map as MapIcon} from 'lucide-react'
import './location.css'
type Place={id:number,name:string,address:string,link:string}
type Zone={id:number,name:string,low:number,high:number}
function coordinates(link:string){
 try{
 const u=new URL(link)
 const pair=u.searchParams.get('ll')||u.searchParams.get('pt')
 const q=u.searchParams.get('q')||u.searchParams.get('query')||u.searchParams.get('destination')||u.searchParams.get('center')||''
 const google=u.href.match(/!3d(-?[\d.]+)!4d(-?[\d.]+)/)
 const point=google?[+google[1],+google[2]]:pair?pair.split(',').slice(0,2).map(Number).reverse():q.split(',').map(Number)
 if(point.length===2&&Math.abs(point[0])<=85&&Math.abs(point[1])<=180)return point
 }catch{}
 return null
}
export function Location({branches,zones,price}:{branches:Place[],zones:Zone[],price:(a:number,b:number)=>string}){
 const [idx,choose]=useState(0)
 const b=branches[idx]
 const pin=coordinates(b?.link||'')
 const [lat,lon]=pin||[40.783,72.34]
 const d=pin?.005:.057
 const frame='https://www.openstreetmap.org/export/embed.html?bbox='+[lon-d,lat-d*.68,lon+d,lat+d*.68].join(',')+'&layer=mapnik'+(pin?'&marker='+lat+','+lon:'')
 const url=b?.link||'https://www.openstreetmap.org/#map=13/40.783/72.34'
 return <footer id="info">
 <div className="contactTitle"><h2>Biz bilan <em>bog‘laning</em></h2><span><Clock3 size={19}/>02:00 gacha ochiq</span></div>
 <div className="contactGrid">
 <div className="mapBox">
 {branches.length>1&&<select aria-label={'Filial'} value={idx} onChange={e=>choose(+e.target.value)}>{branches.map((x,i)=><option key={x.id} value={i}>{x.name}</option>)}</select>}
 <iframe key={frame} src={frame} loading="lazy" title={pin?b.name:'Andijon shahar xaritasi'} referrerPolicy="no-referrer"/>
 <div className="mapLabel"><MapPin/><div><b>{pin?b.name:'Andijon shahri'}</b><small>{pin?b.address:'Shahar xaritasi'}</small></div>
 <a href={url} target="_blank" rel="noopener noreferrer"><MapIcon size={18}/>{b?.link?'Filialni ochish':'Xaritani ochish'}</a></div>
 </div>
 <div className="rates"><h3><Truck/> {'Yetkazib berish'}</h3>{zones.map(z=><div key={z.id}><span>{z.name}</span><strong>{z.high?price(z.low,z.high):'Bepul'}</strong></div>)}
 <div className="phones">{['+998 93 130 06 56','+998 50 727 20 25'].map(phone=><a key={phone} href={'tel:'+phone.replaceAll(' ','')}><Phone size={18}/>{phone}</a>)}</div></div>
 </div>
 <div className="signoff"><a href="#root"><Hamburger/> AHSAN FAST FOOD</a><small>Sinov rejimi · To‘lov olinmaydi</small><a href="#menu">Menyu</a></div>
 </footer>
}
