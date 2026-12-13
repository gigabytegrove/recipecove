/* First-party persistent sessions. Only same-origin authenticated API requests
   are intercepted; refresh credentials never leave the HttpOnly cookie. */
(() => {
  "use strict";
  const send=window.fetch.bind(window), key="forknook-token", markerPrefix="browser:";
  const refreshPath="/api/v2/auth/session/refresh", logoutPath="/api/v2/auth/session/logout";
  const loginPaths=new Set(["/api/v2/auth/login","/api/v2/setup/complete"]);
  const browserHeader="X-RecipeCove-Browser-Session";
  let cached=null, pending=null;
  function identityChanged(old,marker){
    if(localStorage.getItem(key)===old||sessionStorage.getItem(key)===old){localStorage.setItem(key,marker);sessionStorage.removeItem(key)}
    if(typeof window.recipeCoveSessionIdentity==="function")window.recipeCoveSessionIdentity(old,marker);
  }
  async function renew(identity,force=false){
    if(!identity)return {token:"",marker:""};
    if(!force&&cached&&cached.marker===identity&&cached.until>Date.now()+60000)return cached;
    if(pending&&pending.identity===identity)return pending.promise;
    const promise=(async()=>{
      const response=await send(refreshPath,{method:"POST",credentials:"same-origin",cache:"no-store",
        headers:{Authorization:"Bearer "+identity,[browserHeader]:"1"}});
      if(!response.ok){const error=new Error("Session renewal failed");error.response=response;throw error}
      const data=await response.json();
      if(typeof data.token!=="string"||!data.token.startsWith("rca.")||typeof data.session_id!=="string"||!(data.expires_in>0))
        throw new Error("Invalid session renewal response");
      const marker=markerPrefix+data.session_id;
      identityChanged(identity,marker);
      cached={token:data.token,marker,until:Date.now()+data.expires_in*1000};
      return cached;
    })();
    pending={identity,promise};
    try{return await promise}finally{if(pending?.promise===promise)pending=null}
  }
  window.RecipeCoveSessions={renew,clear(){cached=null;pending=null}};
  window.fetch=async function(input,options){
    const url=new URL(input instanceof Request?input.url:input,location.href);
    if(url.origin!==location.origin||!url.pathname.startsWith("/api/v2/")||url.pathname===refreshPath)
      return send(input,options);
    const headers=new Headers(options?.headers||(input instanceof Request?input.headers:undefined));
    if(loginPaths.has(url.pathname)){
      cached=null;
      headers.set(browserHeader,"1");
      return send(input,{...options,headers});
    }
    const auth=headers.get("Authorization");
    if(!auth?.startsWith("Bearer "))return send(input,options);
    const identity=auth.slice(7);
    if(url.pathname===logoutPath||url.pathname==="/api/v2/auth/logout"){
      cached=null;
      headers.set(browserHeader,"1");
      return send(logoutPath,{...options,headers,credentials:"same-origin"});
    }
    let session;
    try{session=await renew(identity)}catch(error){if(error.response)return error.response;throw error}
    headers.set("Authorization","Bearer "+session.token);
    let response=await send(input,{...options,headers});
    if(response.status===401&&response.headers.get("X-RecipeCove-Session-Status")==="refresh"&&!(input instanceof Request)){
      try{session=await renew(session.marker,true)}catch(error){if(error.response)return error.response;throw error}
      headers.set("Authorization","Bearer "+session.token);
      response=await send(input,{...options,headers});
    }
    return response;
  };
})();
