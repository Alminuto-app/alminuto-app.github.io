// Al Minuto web: sustituye la base de datos de Claude por data.json (mismo formato de colecciones).
// Las imagenes se sirven en /_blob/<id>, igual que en la app de Claude.
window.claude={use:async function(k){
 if(k!=="db")return null;
 var subs=[],data=null,stamp="";
 function snap(o){return{docs:Object.keys(o||{}).map(function(id){return{id:id,data:function(){return o[id]}}})}}
 async function load(){try{var r=await fetch("data.json?t="+Date.now(),{cache:"no-store"});if(!r.ok)return;var t=await r.text();if(t===stamp)return;stamp=t;data=JSON.parse(t);subs.forEach(function(f){f()})}catch(e){}}
 function sub(f){subs.push(f);if(data)f()}
 var db={
  collection:function(n){return{onSnapshot:function(cb){sub(function(){cb(snap(data[n]))})}}},
  doc:function(p){var a=p.split("/");return{onSnapshot:function(cb){sub(function(){var x=(data[a[0]]||{})[a[1]];cb({exists:!!x,data:function(){return x}})})}}}
 };
 load();setInterval(load,5*60e3);document.addEventListener("visibilitychange",function(){if(!document.hidden)load()});
 return db}};
