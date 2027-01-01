// Dayline and 8 Billion. Keep search terms, URLs and click identifiers in the browser.
(() => {
  try {
    if (location.origin !== "https://zacolabs.github.io" ||
        navigator.globalPrivacyControl || navigator.doNotTrack === "1") return;
    const eight = document.currentScript?.dataset?.product === "8billion";
    const key = eight ? "8billion.search.v1" : "dayline.search.v1";
    const guide = location.pathname.startsWith("/guides/") ||
      ["ko", "en"].some(lang =>
        location.pathname.startsWith("/" + (eight ? "8billion" : "dayline") + "/" + lang + "/guides/"));
    const ref = document.referrer && new URL(document.referrer);
    const query = new URLSearchParams(location.search);
    const paid = [...query.keys()].some(k =>
      /^(gclid|dclid|msclkid|gbraid|wbraid|fbclid|n_media|n_campaign|n_ad|kakao_ad_id|utm_.*)$/i.test(k));
    const search = ref && /^(?:(?:www\.)?google\.(?:com|co\.kr|co\.jp|co\.uk|de|fr|ca|com\.au|co\.in|es|it|com\.br|com\.tw)|(?:m\.)?search\.(?:naver\.com|daum\.net)|(?:www\.)?(?:bing\.com|duckduckgo\.com|ecosia\.org)|search\.yahoo\.com)$/.test(ref.hostname);
    const reload = performance.getEntriesByType("navigation")[0]?.type === "reload";
    let s = JSON.parse(sessionStorage.getItem(key) || "null");
    if (paid || (!reload && !search && ref?.origin !== location.origin)) {
      sessionStorage.removeItem(key);
      return;
    }
    if (search && !reload) {
      s = {visit:crypto.randomUUID(),entry:guide?"guide":"web",until:Date.now()+1800000};
      sessionStorage.setItem(key,JSON.stringify(s));
    }
    if (!s || Date.now()>=s.until) return;
    const sent = new Set();
    function send(action) {
      if (sent.has(action) || Date.now()>=s.until || JSON.parse(sessionStorage.getItem(key)||"null")?.visit!==s.visit) return;
      sent.add(action);
      fetch("https://zacolabs-admin.pages.dev/api/organic" + (eight ? "/8billion" : ""),{
        method:"POST",credentials:"omit",keepalive:true,referrerPolicy:"no-referrer",redirect:"error",
        headers:{"Content-Type":"text/plain"},
        body:JSON.stringify({visit:s.visit,entry:s.entry,action})
      }).catch(()=>sent.delete(action));
    }
    send(!guide && s.entry==="guide"?"product":"visit");
    document.addEventListener("click",e=>{
      const a=e.target.closest?.("a[href]");
      if(!a || !e.isTrusted) return;
      if (eight) {
        if (a.href==="https://play.google.com/store/apps/details?id=com.zacolabs.onein8Billion") send("store");
        return;
      }
      if (a.href==="https://play.google.com/store/apps/details?id=com.zacolabs.dayline" ||
          a.href==="https://apps.apple.com/app/id6818821647") send("store");
      if(a.href.startsWith("intent://today#Intent;scheme=dayline;")) send("intent");
    },true);
  } catch { /* Navigation should also work with storage disabled. */ }
})();
