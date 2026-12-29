// avelina.com.mx: sirve los archivos igual que Netlify, sin redirigir los .html.
export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.hostname === "www.avelina.com.mx") {
      url.hostname = "avelina.com.mx";
      return Response.redirect(url.href, 301);
    }
    const pedir = (ruta) => env.ASSETS.fetch(new Request(new URL(ruta, url), request));
    const ruta = url.pathname;
    const r = await pedir(ruta.endsWith("/") ? `${ruta}index.html` : ruta);
    if (r.status !== 404) return r;
    if (!ruta.endsWith("/") && (await pedir(`${ruta}/index.html`)).status !== 404) {
      url.pathname = `${ruta}/`;
      return Response.redirect(url.href, 301);
    }
    const p = await env.ASSETS.fetch(new URL("/404.html", url));
    return new Response(p.body, { status: 404, headers: p.headers });
  },
};
