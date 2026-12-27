import React,{useEffect,useRef,useState} from 'react'
import * as THREE from 'three'
import {OrbitControls} from 'three/examples/jsm/controls/OrbitControls.js'
import {colors,type Item,type Link} from './model'

export function Space({items,links,select,exit}:{items:Item[],links:Link[],select:(id:string)=>void,exit:()=>void}){
 const host=useRef<HTMLDivElement>(null),cb=useRef(select)
 cb.current=select
 const [failed,fail]=useState(false)
 useEffect(()=>{
  const el=host.current!
  let renderer:THREE.WebGLRenderer
  try{
   const canvas=document.createElement('canvas')
   const context=canvas.getContext('webgl2',{antialias:true})
   if(!context)throw new Error()
   renderer=new THREE.WebGLRenderer({canvas,context})
  }catch{fail(true);return}
  const canvas=renderer.domElement
  canvas.setAttribute('aria-label','3D project structure. Drag to orbit or scroll to zoom.')
  el.append(canvas)
  renderer.setPixelRatio(Math.min(window.devicePixelRatio,2))
  const scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(45,1,.1,1000)
  scene.background=new THREE.Color('#101c30')
  const controls=new OrbitControls(camera,canvas)
  const nodes=new Map<string,THREE.Mesh>()
  const labels:THREE.Sprite[]=[]
  const resources:Array<{dispose:()=>void}>=[]
  const shape=new THREE.IcosahedronGeometry(.44,2)
  resources.push(shape)
  scene.add(new THREE.AmbientLight(0xffffff,1.6))
  const light=new THREE.DirectionalLight(0xffffff,2.2);light.position.set(4,8,6);scene.add(light)
  const box=new THREE.Box3()
  items.forEach((i,n)=>{
    const mat=new THREE.MeshStandardMaterial({color:colors[i.type],metalness:.16,roughness:.35})
    resources.push(mat)
    const mesh=new THREE.Mesh(shape,mat)
    mesh.position.set(i.x/62,-i.y/50,Math.sin(n*1.8)*1.65)
    mesh.name=i.id;nodes.set(i.id,mesh);scene.add(mesh);box.expandByPoint(mesh.position)
    const label=document.createElement('canvas');label.width=512;label.height=80
    const ctx=label.getContext('2d')!
    ctx.fillStyle='#eff7ff';ctx.font='600 34px Segoe UI';ctx.textAlign='center'
    ctx.fillText(i.label,256,48,500)
    const texture=new THREE.CanvasTexture(label);texture.colorSpace=THREE.SRGBColorSpace
    const sm=new THREE.SpriteMaterial({map:texture,depthTest:false})
    resources.push(sm,texture)
    const sprite=new THREE.Sprite(sm)
    sprite.position.copy(mesh.position);sprite.position.y-=.85;sprite.scale.set(4.7,.735,1);sprite.name=i.id
    labels.push(sprite);scene.add(sprite)
  })
  const lineMat=new THREE.LineBasicMaterial({color:'#79dfcd'});resources.push(lineMat)
  for(const l of links){
    const a=nodes.get(l.from),b=nodes.get(l.to)
    if(!a||!b)continue
    const delta=b.position.clone().sub(a.position)
    if(delta.length()<1)continue
    const tip=new THREE.Mesh(new THREE.ConeGeometry(.115,.36,12),new THREE.MeshBasicMaterial({color:'#78efda'}))
    resources.push(tip.geometry,tip.material)
    tip.position.copy(b.position).addScaledVector(delta.normalize(),-.7)
    tip.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),delta)
    scene.add(tip)
    const geo=new THREE.BufferGeometry().setFromPoints([a.position,b.position]);resources.push(geo)
    scene.add(new THREE.Line(geo,lineMat))
  }
  box.getCenter(controls.target)
  function render(){renderer.render(scene,camera)}
  function size(){
   const w=Math.max(1,el.clientWidth),h=Math.max(1,el.clientHeight)
   camera.aspect=w/h;camera.updateProjectionMatrix();renderer.setSize(w,h)
   render()
  }
  size()
  const extent=box.getSize(new THREE.Vector3())
  const distance=1.6*Math.max((extent.x+4)/camera.aspect,extent.y+2,7)
  camera.position.copy(controls.target).add(new THREE.Vector3(distance*.24,distance*.08,distance))
  controls.addEventListener('change',render);controls.update();controls.saveState()
  const observer=new ResizeObserver(size);observer.observe(el)
  const ray=new THREE.Raycaster()
  canvas.onclick=e=>{
   const rect=canvas.getBoundingClientRect()
   ray.setFromCamera(new THREE.Vector2(2*(e.clientX-rect.left)/rect.width-1,1-2*(e.clientY-rect.top)/rect.height),camera)
   const match=ray.intersectObjects([...nodes.values(),...labels])[0]
   if(match)cb.current(match.object.name)
  }
  canvas.ondblclick=()=>controls.reset()
  canvas.addEventListener('webglcontextlost',()=>fail(true))
  render()
  return ()=>{observer.disconnect();controls.dispose();resources.forEach(r=>r.dispose());renderer.dispose();canvas.remove()}
 },[items,links])
 return <div className="s-space" ref={host}>{failed?<div className="s-empty">WebGL 2 unavailable. <button onClick={exit}>Use 2D map</button></div>:<span>Drag to orbit · Scroll to zoom · Double-click to reset</span>}</div>
}
