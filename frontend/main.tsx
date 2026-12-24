import {Location} from './Location'
import {useEffect,useRef,useState} from 'react'
import {createRoot} from 'react-dom/client'
import {ShoppingBag,MapPin,Phone,Clock3,Plus,Minus,X,CheckCircle,Hamburger,Truck,LayoutGrid,Sandwich,Drumstick,Pizza,Layers,Package} from 'lucide-react'
import './style.css'
import './redesign.css'
import './stage.css'
import './detail.css'
import Showcase from './Showcase'

type Price={id:number,name:string,low:number,high:number}
type Product=Price & {ingredients?:string,discount:number,original:number,image:number,photo:string,category:string}
type Branch={id:number,name:string,address:string,link:string,position:string}
type Menu={pending:number[],products:Product[],zones:Price[],branches:Branch[]}
type Cart=Record<number,number>
const fmt=(n:number)=>n.toLocaleString('en-US').replaceAll(',',' ')
const price=(a:number,b:number)=>fmt(a)+(a===b?'':'–'+fmt(b))+' '+'so‘m'
const startMenu=location.pathname==='/menu/'||new URLSearchParams(location.search).has('menu')||/tgWebApp(Data|Platform|Version|StartParam)=/.test(location.hash+location.search)
function Places({list}:{list:Branch[]}){
 return <>{list.map(b=><aside key={b.id}><MapPin/><div><strong>{b.name}</strong> {b.address}</div>{b.link&&<a href={b.link} target="_blank" rel="noopener noreferrer">Xaritada ochish</a>}</aside>)}</>
}
function Food({p}:{p:Product}){
 return p.photo?<img className="food" src={p.photo} alt={p.name}/>:<div className="food" role="img" aria-label={p.name} style={{backgroundPosition:p.image%3*50+'% '+Math.floor(p.image/3)*50+'%'}}/>
}
import './order.css'
function App(){


 const [menu,setMenu]=useState<Menu>(),[failed,fail]=useState(false)
 const [cart,setCart]=useState<Cart>(()=>{try{return JSON.parse(localStorage.ahsanCart2)||{}}catch{return {}}})
 const [zone,setZone]=useState(0),[cat,setCat]=useState('Barchasi')
 const [busy,setBusy]=useState(false),[error,setError]=useState(''),[done,setDone]=useState(0)
 const [customer,setCustomer]=useState(''),[phone,setPhone]=useState('')
 const [clear,setClear]=useState(false),[last,setLast]=useState<number|null>(null)
 const [cancelId,setCancelId]=useState(0),[cancelled,setCancelled]=useState(0)
 const detail=useRef<HTMLDialogElement>(null)
 const [item,setItem]=useState<Product|null>(null)
 const [units,setUnits]=useState(1)
 function inspect(p:Product){
   setItem(p);setUnits(1)
   detail.current?.showModal()
   detail.current?.scrollTo(0,0)
 }
 const modal=useRef<HTMLDialogElement>(null)
 useEffect(()=>{fetch('/api/menu/').then(r=>r.json()).then(setMenu).catch(()=>fail(true))},[])
 useEffect(()=>{try{localStorage.ahsanCart2=JSON.stringify(cart)}catch{}},[cart])
 useEffect(()=>{if(menu&&['#info','#menu'].includes(location.hash))document.getElementById(location.hash.slice(1))?.scrollIntoView()},[menu])
 if(!menu)return <aside>{failed?'Menyu yuklanmadi. Sahifani yangilang.':'Yuklanmoqda…'}</aside>
 const {products,zones,branches}=menu

 const cats=['Barchasi',...new Set(products.map(p=>p.category))]
 const chosen=products.filter(p=>Number.isInteger(cart[p.id])&&cart[p.id]>0&&cart[p.id]<=99)
 const count=chosen.reduce((s,p)=>s+cart[p.id],0)
 const delivery=zones.find(z=>z.id===zone)
 const sum=(key:'low'|'high')=>chosen.reduce((s,p)=>s+p[key]*cart[p.id],delivery?.[key]||0)
 const total=price(sum('low'),sum('high'))
 function change(id:number,n:number){setClear(false);setError("");setLast(n===1&&(cart[id]||0)<99?id:null);setCart(old=>({...old,[id]:Math.max(0,Math.min(99,(old[id]||0)+n))}))}
 function controls(p:Product){
  return <div className="qty">{cart[p.id]>0&&<><button aria-label={'Kamaytirish'} onClick={()=>change(p.id,-1)}><Minus/></button>{cart[p.id]}</>}<button className={cart[p.id]>0?'add':'add orderNow'} aria-label={'Buyurtma berish'+' · '+p.name} onClick={()=>change(p.id,1)} disabled={cart[p.id]>=99}>{cart[p.id]>0?<Plus/>:'Buyurtma berish'}</button></div>
 }
 async function cancelOrder(id:number){
   setBusy(true);setError('')
   try{
    const r=await fetch('/api/demo/'+id+'/cancel/',{method:'POST',headers:{'X-CSRFToken':document.cookie.match(/(?:^|; )csrftoken=([^;]+)/)?.[1]||''}})
    if(r.ok||r.status===409||r.status===404){
      setMenu(m=>m&&({...m,pending:m.pending.filter(i=>i!==id)}))
      setCancelId(0)
    }
    if(!r.ok){setError(r.status===409?'Buyurtma holati o‘zgargan. Bekor qilib bo‘lmaydi.':'Bekor qilish amalga oshmadi.');return}
    setDone(0);setCancelled(id)
   }catch{setError('Ulanishni tekshirib, qayta urinib ko‘ring.')}finally{setBusy(false)}
 }
 function open(){setClear(false);setCancelled(0);setCancelId(0);setDone(0);setError('');modal.current?.showModal()}
 async function save(){
  if(customer.trim().length<2||!/\p{L}/u.test(customer)){setError('Ismingizni kiriting.');return}
  if(!/^(?:\+?998)?[0-9]{9}$/.test(phone.replace(/[\s()-]/g,''))){setError('Telefon raqamingizni tekshiring. Masalan, +998 90 123 45 67.');return}
  setBusy(true);setError('')
  try{
   const r=await fetch('/api/demo/',{method:'POST',headers:{'Content-Type':'application/json','X-CSRFToken':document.cookie.match(/(?:^|; )csrftoken=([^;]+)/)?.[1]||''},body:JSON.stringify({customer:customer.trim(),phone,zone,items:chosen.map(p=>({id:p.id,qty:cart[p.id]})),estimate:[sum('low'),sum('high')]})})
   if(!r.headers.get('content-type')?.includes('application/json')){
    setError(r.status===403?'Kirish muddati tugadi. Menyuni qayta oching.':'Server javob bermadi. Savatingiz saqlandi.');return
   }
   const data=await r.json()
   if(r.status===409||r.status===400&&data.error?.startsWith('Savatni')){
    const updated:Menu=await fetch('/api/menu/',{cache:'no-store'}).then(res=>res.json())
    setMenu(updated)
    if(!updated.zones.some(z=>z.id===zone))setZone(0)
    setError('Menyu yangilandi. Yangi summani tekshirib, qayta tasdiqlang.');return
   }
   if(!r.ok){setError(data.error);return}
   setLast(null);setMenu(m=>m&&({...m,pending:[data.id,...(m.pending||[])]}));setDone(data.id);setCustomer("");setPhone("");setCart({})
  }catch{setError('Ulanish uzildi. Savatingiz saqlandi.')}finally{setBusy(false)}
 }
 return <>
 <header><a href={startMenu?"#menu":"/"} className="logo"><Hamburger/><span>AHSAN<small>FAST FOOD</small></span></a>
 <a className="quick" href="#menu">Menyu</a><a className="quick" href="#info" aria-label={'Xarita'}><MapPin size={20}/></a><nav><a href="#menu">Menyu</a><a href="#menu" onClick={()=>setCat('Kombo')}>Kombo</a><a href="#info">Xarita va aloqa</a></nav>

 <a className="call" href="tel:+998931300656"><Phone size={18}/> <span>93 130 06 56</span></a>
 <button className="gold" aria-label={'Savat'+' · '+count} onClick={open}><ShoppingBag size={19}/> {'Savat'} · <b key={count}>{count}</b></button></header>
 <Places list={branches.filter(b=>b.position==='top')}/>
 {!startMenu&&<Showcase products={products} inspect={inspect} add={id=>change(id,1)} price={price}/>}
 <section id="menu"><h2>Menyu</h2><div className="cats">{cats.map(c=><button key={c} aria-pressed={cat===c} onClick={e=>{setCat(c);document.getElementById('menu')?.scrollIntoView();e.currentTarget.scrollIntoView({inline:'nearest',block:'nearest'})}}>{(()=>{const Icon=({Barchasi:LayoutGrid,Sendvichlar:Sandwich,Lavash:Layers,Burgerlar:Hamburger,Pitsa:Pizza,Gazaklar:Drumstick,Kombo:Package} as Record<string,typeof Pizza>)[c]||LayoutGrid;return <Icon size={19}/>})()}{c}</button>)}</div>
 <div className="grid">{products.filter(p=>cat==='Barchasi'||cat===p.category).map(p=><article key={p.id} onClick={e=>{if(!(e.target as Element).closest('button,.qty'))inspect(p)}}>
 <button type="button" className="dishOpen" aria-label={p.name+' · '+'haqida'} onClick={()=>inspect(p)}><Food p={p}/>{p.discount>0&&<span className="sale">−{p.discount}%</span>}<small>{p.category}</small><span className="dishTitle">{p.name}</span></button><div className="row"><strong>{p.discount>0&&<del>{fmt(p.original)} {'so‘m'}</del>}{price(p.low,p.high)}</strong>{controls(p)}</div></article>)}</div>
 {!products.length&&<p>Hozircha taomlar mavjud emas.</p>}</section>
 <Places list={branches.filter(b=>b.position==='bottom')}/>
 <Location branches={branches} zones={zones} price={price}/>
 {count>0&&<div className="dock cartDock"><button className="gold" onClick={open}>Savat ({count}) · {total}</button>{last!==null&&<button className="undo" onClick={()=>change(last,-1)}>Bekor qilish</button>}</div>}
 <dialog className="detail" aria-labelledby="dishName" ref={detail} onClick={e=>{if(e.target===e.currentTarget)detail.current?.close()}}>
 {item&&<div className="sheet">
 <div className="dishPhoto"><Food p={item}/>{item.discount>0&&<span className="sale">−{item.discount}%</span>}
 <button className="dismiss" aria-label={'Yopish'} onClick={()=>detail.current?.close()}><X size={21}/></button></div>
 <div className="dishBody">
 <small>{item.category}</small><h2 id="dishName">{item.name}</h2>
 <div className="dishPrice">{price(item.low,item.high)}{item.discount>0&&<del>{fmt(item.original)} {'so‘m'}</del>}</div>
 {item.ingredients?.trim()&&<div className="ingredients"><b>Tarkibi</b><p>{item.ingredients.trim()}</p></div>}
 <div className="choose"><div><b>Miqdor</b>{cart[item.id]>0&&<small>Savatda {cart[item.id]} {'ta'}</small>}</div>
 <div className="stepper"><button disabled={units<=1} aria-label={'Bitta kamaytirish'} onClick={()=>setUnits(units-1)}><Minus size={19}/></button><b>{units}</b><button disabled={units+(cart[item.id]||0)>=99} aria-label={'Bitta qo‘shish'} onClick={()=>setUnits(units+1)}><Plus size={19}/></button></div></div>
 </div>
 <div className="dishActions">
 <button onClick={()=>detail.current?.close()}>Ortga qaytish</button>
 <button className="buy" onClick={()=>{detail.current?.close();if(!(cart[item.id]>=99))change(item.id,units);open()}}>
 {cart[item.id]>=99?'Savatni ochish':<>Sotib olish <span>{price(item.low*units,item.high*units)}</span></>}
 </button></div></div>}
 </dialog>
 <dialog ref={modal} onCancel={e=>{if(busy)e.preventDefault()}}><div className="row"><h2>Savat</h2><button disabled={busy} aria-label={'Yopish'} onClick={()=>modal.current?.close()}><X/></button></div>
 {done?<p><CheckCircle/> {'Sinov'} #{done} {'saqlandi. Restoranga yuborilmadi.'}</p>:!count?<p>Savat bo‘sh</p>:<fieldset disabled={busy}>
 {clear?<div className="emptyAsk"><p>Savatdagi barcha taomlar olib tashlansinmi?</p><button className="gold" onClick={()=>{setCart({});setLast(null);setClear(false);setError('')}}>Ha, bo‘shatish</button><button onClick={()=>setClear(false)}>Savatga qaytish</button></div>:<><button className="remove" onClick={()=>setClear(true)}>Savatni bo‘shatish</button>
 {chosen.map(p=><div key={p.id} className="row line"><div>{p.name}<small>{price(p.low*cart[p.id],p.high*cart[p.id])}</small><button className="remove" onClick={()=>change(p.id,-cart[p.id])}>Olib tashlash</button></div>{controls(p)}</div>)}
 <label>Yetkazish hududi<select value={zone} onChange={e=>setZone(Number(e.target.value))}><option value={0}>Olib ketish</option>{zones.map(z=><option key={z.id} value={z.id}>{z.name}</option>)}</select></label>
 {delivery&&<p>Yetkazish · {delivery.high?price(delivery.low,delivery.high):'Bepul'}</p>}
 <div className="row"><b>{sum('low')===sum('high')?'Jami':'Taxminiy jami'}</b><strong>{total}</strong></div>
 <div className="customer">
 <p>Administratorlar siz bilan bog‘lanishi uchun ismingiz va telefon raqamingizni kiriting.</p>
 <label>Ismingiz<input required autoComplete="given-name" maxLength={80} value={customer} placeholder={'Ismingiz'} onChange={e=>{setCustomer(e.target.value);setError('')}}/></label>
 <label>Telefon raqamingiz<input type="tel" inputMode="tel" required autoComplete="tel" maxLength={30} placeholder="+998 90 123 45 67" value={phone} onChange={e=>{setPhone(e.target.value);setError('')}}/></label>
 </div><p>Faqat sinov bazasiga saqlanadi. Restoranga yuborilmaydi.</p>
 <button className="gold" onClick={save}>{busy?'Saqlanmoqda…':'Sinovni saqlash'}</button></>}</fieldset>}
 {cancelled>0&&<p role="status">Sinov buyurtmasi #{cancelled} {'bekor qilindi.'}</p>}
 {menu.pending?.map(id=><div key={id} className="pending">{cancelId===id?<><p>#{id} {'buyurtma bekor qilinsinmi?'}</p><button disabled={busy} onClick={()=>cancelOrder(id)}>Ha, bekor qilish</button><button disabled={busy} onClick={()=>setCancelId(0)}>Yo‘q</button></>:<button disabled={busy} className="remove" onClick={()=>setCancelId(id)}>#{id} {'buyurtmani bekor qilish'}</button>}</div>)}
 {error&&<p role="alert">{error}</p>}</dialog></>
}
createRoot(document.getElementById('root')!).render(<App/>)






