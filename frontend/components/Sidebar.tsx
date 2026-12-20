'use client';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { LayoutDashboard, Mail, Rocket, Send } from 'lucide-react';
const items=[{href:'/dashboard',label:'Dashboard',Icon:LayoutDashboard},{href:'/templates',label:'Templates',Icon:Mail},{href:'/campaign',label:'Campaign',Icon:Rocket}];
export default function Sidebar(){const path=usePathname();return <aside className="sidebar"><div className="brand"><span className="brandmark"><Send size={19}/></span>EmailPro</div><nav>{items.map(({href,label,Icon})=><Link key={href} href={href} className={`navlink ${path===href?'active':''}`}><Icon size={18}/>{label}</Link>)}</nav><div className="sidefoot">EMAIL CAMPAIGN WORKSPACE<br/>Secure admin console<br/><span style={{color:'#71819d'}}>Version 1.0 · Local environment</span></div></aside>}
