"use strict";
const $=id=>document.getElementById(id), token=document.querySelector('meta[name="paperfig-token"]').content;
let project=null, selected="", history=[], future=[], renderSeq=0, drag=null, place=null, busy=false;
const clone=x=>JSON.parse(JSON.stringify(x));
function status(s,error=false){$("status").textContent=s;$("status").classList.toggle("error",error);}
async function api(path,body,blob=false){
 const res=await fetch("/api/"+path,{method:"POST",headers:{"Content-Type":"application/json","X-PaperFig-Token":token},body:JSON.stringify(body)});
 if(!res.ok){let v=await res.json().catch(()=>({error:"Request failed"}));throw Error(v.error||"Request failed");}
 return blob?res.blob():res.json();
}
async function task(fn){
 if(busy)return;
 busy=true;try{await fn();}catch(e){status(e.message,true);}finally{busy=false;}
}
const designFields={venue:"venue",width_pt:"width",palette:"palette",figure_type:"figureType",requirements:"requirements"};
function design(){
 const d=Object.fromEntries(Object.entries(designFields).map(([k,id])=>[k,$(id).value]));
 d.width_pt=Number(d.width_pt);return d;
}
function lines(){ $("lines").textContent=$("source").value.split(/\r?\n/).map((s,i)=>"L"+(i+1)+": "+s).join("\n").slice(0,180000);}
$("source").addEventListener("input",lines);
function download(blob,name){const a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);}
function fileBase64(file){return new Promise((resolve,reject)=>{let reader=new FileReader();reader.onload=()=>resolve(String(reader.result).split(",")[1]);reader.onerror=reject;reader.readAsDataURL(file);});}
function push(){if(project){history.push(clone(project));if(history.length>40)history.shift();future=[];}}
function invalidateAudit(){ $("report").textContent="Edits since last audit. Run audit again."; }
function setProject(p,remember=true){if(remember)push();project=p;selected="";place=null;sync();invalidateAudit();render();}
function sync(){
 if(!project)return;
 const d=project.design;
 for(const [k,id] of Object.entries(designFields))$(id).value=d[k]??"";
 $("source").value=project.source||"";lines();$("policy").textContent=(d.policy_warnings||[]).join(" ");$("height").value=project.layout.height;$("phaseFont").value=project.layout.phase_font;$("title").value=project.spec.title;$("caption").value=project.spec.caption;
 $("spec").value=JSON.stringify(project.spec,null,2);
 $("dimensions").textContent=project.layout.width+" × "+project.layout.height+" pt";
 let sel=$("selection");sel.replaceChildren(new Option("—",""));
 project.spec.nodes.forEach(n=>sel.add(new Option("Node · "+n.label,"n:"+n.id)));
 project.spec.edges.forEach((e,i)=>sel.add(new Option("Edge · "+e.source+" → "+e.target,"e:"+i)));
 if(!Array.from(sel.options).some(o=>o.value===selected))selected="";
 sel.value=selected;inspector();
}
function requireProject(){if(!project)throw Error("Generate, import or load a project first.");return project;}
async function loadProject(path,body,message){setProject((await api(path,body)).project);status(message);}
function commit(mut){
 requireProject();let next=clone(project);mut(next);
 return api("preview",{project:next}).then(v=>{++renderSeq;push();project=next;sync();invalidateAudit();show(v);});
}
function show(v){
 const stage=document.createElement("div");stage.className="figure-stage";
 stage.innerHTML=v.svg; // server creates SVG using XML escaping and validates every editable style.
 $("canvas").replaceChildren(stage);
 sizeSvg();showReference();highlight();$("warnings").textContent=v.geometry.warnings.length?v.geometry.warnings.join("\n"):"No warnings from current basic geometry checks. Run measured audit and inspect visually.";
}
async function render(){
 if(!project)return;let n=++renderSeq;
 try{let v=await api("preview",{project});if(n===renderSeq)show(v);}catch(e){if(n===renderSeq)status(e.message,true);}
}
function sizeSvg(){const svg=$("canvas").querySelector("svg");if(svg&&project)svg.style.width=(project.layout.width*4/3*Number($("zoom").value)/100)+"px";}
// Reference state is deliberately outside project/history/API/export payloads.
let reference=null, referenceSeq=0;
function referenceFit(width,height,pixelsX,pixelsY){
 if(![width,height,pixelsX,pixelsY].every(x=>Number.isFinite(x)&&x>0))throw Error("Invalid reference dimensions.");
 const scale=Math.min(width/pixelsX,height/pixelsY);
 return {scale, mismatch:Math.abs((width/height)/(pixelsX/pixelsY)-1)>.01};
}
function showReference(){
 const stage=$("canvas").querySelector(".figure-stage");
 if(stage)stage.querySelector(".reference-overlay")?.remove();
 if(!reference){$("referenceInfo").textContent="No reference loaded.";return;}
 let info=reference.width+" × "+reference.height+" px · local only";
 if(stage&&project){
  const fit=referenceFit(project.layout.width,project.layout.height,reference.width,reference.height);
  info+=" · "+fit.scale.toFixed(4)+" pt/reference px";
  if(fit.mismatch)info+=" · Aspect ratios differ: centered without stretching; crop reference or adjust canvas before precise comparison.";
  const img=document.createElement("img");
  img.className="reference-overlay";img.alt="";img.setAttribute("aria-hidden","true");
  img.src=reference.url;img.hidden=!$("referenceVisible").checked;
  img.style.opacity=Number($("referenceOpacity").value)/100;
  stage.append(img);
 }else info+=" · Load a figure to compare.";
 $("referenceInfo").textContent=info;
}
function clearReference(){
 ++referenceSeq;
 if(reference)URL.revokeObjectURL(reference.url);
 reference=null;$("referenceFile").value="";showReference();
}
$("referenceClear").onclick=clearReference;
$("referenceVisible").onchange=showReference;
$("referenceOpacity").oninput=()=>{
 const img=$("canvas").querySelector(".reference-overlay");
 if(img)img.style.opacity=Number($("referenceOpacity").value)/100;
};
$("referenceFile").onchange=async()=>{
 const file=$("referenceFile").files[0],seq=++referenceSeq;
 if(!file)return;
 if(!["image/png","image/jpeg","image/webp"].includes(file.type)||file.size>15*1024*1024){
  status("Choose a PNG, JPEG or WebP reference up to 15 MiB.",true);return;
 }
 const url=URL.createObjectURL(file);
 let retained=false;
 try{
  const image=new Image();image.src=url;await image.decode();
  if(seq!==referenceSeq)return;
  if(!image.naturalWidth||!image.naturalHeight||image.naturalWidth*image.naturalHeight>40000000)
   throw Error("Reference must contain at most 40 million pixels.");
  if(reference)URL.revokeObjectURL(reference.url);
  reference={url,width:image.naturalWidth,height:image.naturalHeight};retained=true;
  $("referenceVisible").checked=true;showReference();
  status("Reference loaded locally. Adjust opacity and inspect the same insertion width; no image is uploaded or exported.");
 }catch(e){if(seq===referenceSeq)status("Reference could not be loaded: "+e.message,true);}
 finally{if(!retained)URL.revokeObjectURL(url);}
};
$("zoom").oninput=sizeSvg;
$("fitZoom").onclick=()=>{if(!project)return;const z=Math.floor(100*Math.max(1,$("canvas").clientWidth-42)/(project.layout.width*4/3));$("zoom").value=Math.max(10,Math.min(400,z));sizeSvg();};
function highlight(){document.querySelectorAll("#canvas .selected").forEach(e=>e.classList.remove("selected"));if(!selected)return;const elements=$("canvas").querySelectorAll(selected.startsWith("n:")?"[data-node]":"[data-edge]");for(const e of elements){if((e.dataset.node||e.dataset.edge)===selected.slice(2))e.classList.add("selected");}}
function select(v){place=null;selected=v;$("selection").value=v;inspector();highlight();}
$("selection").onchange=()=>select($("selection").value);
function field(parent,label,name,value,type="text",options=null){
 const l=document.createElement("label");l.textContent=label;let el;
 if(options){el=document.createElement("select");options.forEach(o=>el.add(new Option(o,o)));}else if(type==="textarea"){el=document.createElement("textarea");}else{el=document.createElement("input");el.type=type;if(type==="number")el.step=".1";}
 el.dataset.field=name;el.value=value??"";l.append(el);parent.append(l);return el;
}
function inspector(){
 let p=$("inspector");p.replaceChildren();if(!project||!selected)return;
 let node=selected.startsWith("n:"),id=selected.slice(2);
 let item=node?project.spec.nodes.find(n=>n.id===id):project.spec.edges[Number(id)],g=node?project.layout.nodes[id]:project.layout.edges[Number(id)];
 if(!item||!g)return;
 field(p,"Label","label",item.label);field(p,"Evidence (Lx: exact quote)","evidence",item.evidence,"textarea");
 if(node){
  field(p,"Role","role",item.role,"text",["input","process","contribution","decision","output","store"]);
  field(p,"Phase","phase",item.phase,"text",project.spec.phases);
 }else{
  const ids=project.spec.nodes.map(n=>n.id);
  field(p,"Source node","source",item.source,"text",ids);field(p,"Target node","target",item.target,"text",ids);
  field(p,"Kind","kind",item.kind,"text",["data","control","parameter","feedback"]);
  for(const k of ["source_port","target_port"])field(p,k,k,g[k]||"auto","text",["auto","left","right","top","bottom"]);
  field(p,"Bends: [[x,y],…] in pt","bends",JSON.stringify(g.bends),"textarea");
  field(p,"Label position [x,y] or null","label_at",JSON.stringify(g.label_at),"textarea");
 }
 const grid=document.createElement("div");grid.className="two";p.append(grid);
 const numbers=node?["x","y","w","h","font","stroke_width"]:["font","stroke_width"];
 const colors=node?["fill","stroke","text"]:["stroke","text"];
 for(const k of numbers)field(grid,k+" (pt)",k,g[k],"number");
 for(const k of colors)field(grid,k,k,g[k],"color");
 const row=document.createElement("div");row.className="row";row.style.marginTop="8px";p.append(row);
 const button=(label,fn)=>{let b=document.createElement("button");b.textContent=label;b.onclick=fn;row.append(b);};
 button("Apply element",()=>task(async()=>{
  const vals=Object.fromEntries([...p.querySelectorAll("[data-field]")].map(e=>[e.dataset.field,e.value]));
  await commit(q=>{
   const n=node?q.spec.nodes.find(n=>n.id===id):q.spec.edges[Number(id)],s=node?q.layout.nodes[id]:q.layout.edges[Number(id)];
   for(const k of (node?["label","evidence","role","phase"]:["label","evidence","source","target","kind"]))n[k]=vals[k];
   for(const k of numbers)s[k]=Number(vals[k]);
   for(const k of colors)s[k]=vals[k];
   if(!node){for(const k of ["source_port","target_port"])s[k]=vals[k];s.bends=JSON.parse(vals.bends);s.label_at=JSON.parse(vals.label_at);}
  });status("Element updated. Audit scientific meaning before export.");
 }));
 if(node){
  const peers=project.spec.nodes.filter(n=>n.id!==id);
  if(peers.length){
   const ref=field(p,"Alignment reference","reference",peers[0].id,"text",peers.map(n=>n.id));
   const align=field(p,"Align / match","alignment","center X","text",["left","center X","right","top","center Y","bottom","width","height"]);
   button("Align to reference",()=>task(async()=>{
    const target=ref.value,mode=align.value;
    await commit(q=>{
     const n=q.layout.nodes[id],r=q.layout.nodes[target];
     if(mode==="left")n.x=r.x;
     else if(mode==="center X")n.x=r.x+(r.w-n.w)/2;
     else if(mode==="right")n.x=r.x+r.w-n.w;
     else if(mode==="top")n.y=r.y;
     else if(mode==="center Y")n.y=r.y+(r.h-n.h)/2;
     else if(mode==="bottom")n.y=r.y+r.h-n.h;
     else if(mode==="width")n.w=r.w;
     else if(mode==="height")n.h=r.h;
     for(const k of ["x","y","w","h"])n[k]=round(n[k]);
    });status("Geometry aligned. Manual arrow bends preserved; inspect routes.");
   }));
  }
 }
 if(!node){
  button("Add bend by click",()=>{place={id:Number(id),kind:"bend"};status("Click canvas to append a bend point.");});
  button("Place label by click",()=>{place={id:Number(id),kind:"label"};status("Click canvas to position the selected arrow label.");});
  button("Reset route",()=>task(async()=>{await commit(q=>{q.layout.edges[Number(id)].bends=[];q.layout.edges[Number(id)].label_at=null;});}));
 }
}
function localPoint(event,svg){let p=svg.createSVGPoint();p.x=event.clientX;p.y=event.clientY;return p.matrixTransform(svg.getScreenCTM().inverse());}
const round=x=>Math.round(x*1000)/1000;
function snap(x){let s=Math.max(.1,Number($("snap").value)||.5);return Math.round(x/s)*s;}
$("canvas").addEventListener("pointerdown",e=>{
 if(busy||!project)return;const svg=$("canvas").querySelector("svg");if(!svg)return;
 if(place){const p=localPoint(e,svg),action=place;place=null;task(async()=>{await commit(q=>{let g=q.layout.edges[action.id];if(action.kind==="bend")g.bends.push([snap(p.x),snap(p.y)]);else g.label_at=[snap(p.x),snap(p.y)];});});return;}
 const n=e.target.closest("[data-node]"),edge=e.target.closest("[data-edge]");
 if(n){e.preventDefault();select("n:"+n.dataset.node);let p=localPoint(e,svg),g=project.layout.nodes[n.dataset.node];drag={id:n.dataset.node,el:n,x:g.x,y:g.y,start:p,svg,pointer:e.pointerId,dx:0,dy:0};$("canvas").setPointerCapture(e.pointerId);}
 else if(edge)select("e:"+edge.dataset.edge);
 else select("");
});
$("canvas").addEventListener("pointermove",e=>{
 if(!drag||e.pointerId!==drag.pointer)return;let p=localPoint(e,drag.svg);drag.dx=snap(drag.x+p.x-drag.start.x)-drag.x;drag.dy=snap(drag.y+p.y-drag.start.y)-drag.y;drag.el.setAttribute("transform","translate("+drag.dx+" "+drag.dy+")");
});
$("canvas").addEventListener("pointerup",e=>{
 if(!drag||e.pointerId!==drag.pointer)return;const d=drag;drag=null;d.el.removeAttribute("transform");
 if(d.dx||d.dy)task(async()=>{await commit(q=>{q.layout.nodes[d.id].x=round(d.x+d.dx);q.layout.nodes[d.id].y=round(d.y+d.dy);});});
});
$("canvas").addEventListener("pointercancel",()=>{if(drag)drag.el.removeAttribute("transform");drag=null;});
$("manuscript").onchange=()=>task(async()=>{const file=$("manuscript").files[0];if(!file)return;if(file.size>15*1024*1024)throw Error("Maximum upload size is 15 MiB.");status("Extracting text locally…");let v=await api("import",{filename:file.name,base64:await fileBase64(file)});$("source").value=v.source;lines();status("Manuscript extracted locally. Select the relevant sections and review extraction before generating.");});
$("natureSingle").onclick=()=>{$("width").value=(89*72/25.4).toFixed(2);};
$("natureDouble").onclick=()=>{$("width").value=(183*72/25.4).toFixed(2);};
$("brief").onclick=()=>task(async()=>{let v=await api("brief",{design:design()});$("policy").textContent="Profile: "+v.profile+" · "+v.publication.font+" · "+v.policy_warnings.join(" ");status("Venue brief checked; use exact template width.");});
$("generate").onclick=()=>task(async()=>{if(!$("consent").checked)throw Error("Explicit consent is required to send manuscript text to the configured model provider.");status("Planning and rendering draft…");await loadProject("generate",{source:$("source").value,design:design(),consent:true,mode:"auto"},"Draft generated. Literal evidence checked; author must verify scientific meaning.");});
$("prompt").onclick=()=>task(async()=>{let v=await api("prompt",{source:$("source").value,design:design()});if(navigator.clipboard){await navigator.clipboard.writeText(v.prompt);status("Prompt copied. Paste into your preferred Agent only if permitted to share the manuscript.");}else{download(new Blob([v.prompt],{type:"text/plain"}),"planner-prompt.txt");status("Planner prompt saved locally.");}});
$("apply").onclick=()=>task(async()=>{await loadProject("project",{source:$("source").value,design:design(),spec:JSON.parse($("spec").value),mode:"auto"},"Imported spec rendered. Verify evidence and publication policy.");});
$("demo").onclick=()=>task(async()=>{status("Rendering synthetic demo…");await loadProject("demo",{},"Synthetic demo loaded. Drag a node or select an arrow.");});
$("redesign").onclick=()=>task(async()=>{
 if(!confirm("Apply new venue, size and palette? Geometry will be recomputed; Undo restores your previous project."))return;
 await loadProject("redesign",{project:requireProject(),design:design(),source:$("source").value,mode:"auto"},"Brief applied and layout recomputed. Review evidence against any changed source text.");
});
$("addNode").onclick=()=>task(async()=>{
 requireProject();const label=prompt("New node label");if(!label||!label.trim())return;
 let id="node1",i=1;while(project.spec.nodes.some(n=>n.id===id))id="node"+(++i);
 const phase=selected.startsWith("n:")?project.spec.nodes.find(n=>n.id===selected.slice(2)).phase:project.spec.phases[0];
 const font=project.design.profile==="nature"?6:8;
 await commit(q=>{
   q.spec.nodes.push({id,label:label.trim(),role:"process",phase,evidence:"Unverified: author must supply source evidence"});
   q.layout.nodes[id]={x:10,y:20,w:Math.min(100,q.layout.width-20),h:26,font,fill:"#F7F7F5",stroke:"#676D70",text:"#25282B",stroke_width:.7};
 });
 select("n:"+id);status("Node added. Move it to the intended location and supply evidence.");
});
$("addEdge").onclick=()=>{
 if(busy||!project)return;
 selected="";highlight();const p=$("inspector");p.replaceChildren();
 const ids=project.spec.nodes.map(n=>n.id);
 const a=field(p,"From","source",ids[0],"text",ids),b=field(p,"To","target",ids[1]||ids[0],"text",ids);
 const l=field(p,"Payload / label","label","data"),k=field(p,"Kind","kind","data","text",["data","control","parameter","feedback"]);
 const ev=field(p,"Evidence","evidence","Unverified: author must supply source evidence","textarea");
 const btn=document.createElement("button");btn.textContent="Create arrow";p.append(btn);
 btn.onclick=()=>task(async()=>{
  const index=project.spec.edges.length,font=project.design.profile==="nature"?6:8;
  await commit(q=>{
   q.spec.edges.push({source:a.value,target:b.value,label:l.value,kind:k.value,evidence:ev.value});
   q.layout.edges.push({bends:[],label_at:null,source_port:"auto",target_port:"auto",font,stroke_width:.7,stroke:"#676D70",text:"#25282B"});
  });select("e:"+index);status("Arrow added. Scientific constraints checked; verify its source evidence.");
 });
};
$("remove").onclick=()=>task(async()=>{
 requireProject();if(!selected)throw Error("Select an element first.");
 const s=selected;if(!confirm(s.startsWith("n:")?"Delete node, connected arrows, and any forbidden paths that reference it? This changes scientific meaning.":"Delete selected arrow? This changes scientific meaning."))return;
 await commit(q=>{
  if(s.startsWith("n:")){
   const id=s.slice(2);q.spec.nodes=q.spec.nodes.filter(n=>n.id!==id);delete q.layout.nodes[id];
   const keep=q.spec.edges.map((e,i)=>({e,g:q.layout.edges[i]})).filter(x=>x.e.source!==id&&x.e.target!==id);
   q.spec.edges=keep.map(x=>x.e);q.layout.edges=keep.map(x=>x.g);
   q.spec.forbidden_paths=q.spec.forbidden_paths.filter(e=>e.source!==id&&e.target!==id);
  }else{let i=Number(s.slice(2));q.spec.edges.splice(i,1);q.layout.edges.splice(i,1);}
 });select("");status("Element removed. Recheck scientific completeness.");
});
document.addEventListener("keydown",e=>{
 if(!busy&&project&&!/^(INPUT|TEXTAREA|SELECT|BUTTON)$/.test(e.target.tagName)&&(e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="z"){e.preventDefault();$(e.shiftKey?"redo":"undo").click();return;}
 if(busy||!project||!selected.startsWith("n:")||/^(INPUT|TEXTAREA|SELECT|BUTTON)$/.test(e.target.tagName)||!["ArrowLeft","ArrowRight","ArrowUp","ArrowDown"].includes(e.key))return;
 e.preventDefault();let s=Math.max(.1,Number($("snap").value)||.5)*(e.shiftKey?10:1),id=selected.slice(2);
 task(async()=>{await commit(q=>{let n=q.layout.nodes[id];n.x=round(n.x+({"ArrowLeft":-s,"ArrowRight":s}[e.key]||0));n.y=round(n.y+({"ArrowUp":-s,"ArrowDown":s}[e.key]||0));});});
});
$("relayout").onclick=()=>task(async()=>{await loadProject("relayout",{project:requireProject(),mode:"auto"},"New automatic layout. Undo to recover previous precision edits.");});
$("applyPage").onclick=()=>task(async()=>{await commit(q=>{q.layout.height=Number($("height").value);q.layout.phase_font=Number($("phaseFont").value);});});
$("applyCaption").onclick=()=>task(async()=>{await commit(q=>{q.spec.title=$("title").value;q.spec.caption=$("caption").value;});});
function restore(from,to){if(!from.length||busy)return;to.push(clone(project));project=from.pop();sync();invalidateAudit();render();}
$("undo").onclick=()=>restore(history,future);
$("redo").onclick=()=>restore(future,history);
$("audit").onclick=()=>task(async()=>{status("Running local publication and evidence audit…");let v=await api("audit",{project:requireProject()});$("report").textContent=JSON.stringify(v,null,2);$("report").parentElement.open=true;status("Audit complete. Evidence matches: "+v.evidence.matched+"/"+v.evidence.checked+". Review typography, geometry and policy warnings.");});
$("save").onclick=()=>task(async()=>{download(new Blob([JSON.stringify(requireProject(),null,2)],{type:"application/json"}),"paperfig-project.json");status("Project saved locally. It includes manuscript text; share only with permission.");});
$("load").onclick=()=>$("projectFile").click();
$("projectFile").onchange=()=>task(async()=>{const f=$("projectFile").files[0];if(!f)return;if(f.size>2_000_000)throw Error("Project too large.");const p=JSON.parse(await f.text());await api("preview",{project:p});setProject(p);status("Editable project reopened.");});
$("export").onclick=()=>task(async()=>{status("Exporting edited vector artwork and audit…");const b=await api("export",{project:requireProject(),dpi:Number($("dpi").value)},true);download(b,"paperfig-export.zip");status("Bundle saved. Open audit.json to check PDF/PNG export status and remaining publication warnings.");});
