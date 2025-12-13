(function(){
    function getCookie(name){
        var v = null;
        if(document.cookie && document.cookie !== ''){
            var parts = document.cookie.split(';');
            for(var i=0;i<parts.length;i++){
                var c = parts[i].trim();
                if(c.substring(0, name.length+1) === (name + '=')){
                    v = decodeURIComponent(c.substring(name.length+1));
                    break;
                }
            }
        }
        return v;
    }

    function initClaimButton(){
        try{
            // solo en páginas de cambio de objeto (url que contiene /change/)
            if(!/\/change\/$/.test(window.location.pathname)) return;
            // intentar obtener id desde la URL (/.../<id>/change/)
            var tokens = window.location.pathname.split('/').filter(Boolean);
            var id = tokens[tokens.length-2];
            if(!id) return;

            // detectar estado y repartidor
            var estadoEl = document.querySelector('#id_estado');
            var repartidorEl = document.querySelector('#id_repartidor');
            var estadoVal = estadoEl ? (estadoEl.value || estadoEl.textContent || '') : '';
            var repartidorVal = repartidorEl ? (repartidorEl.value || repartidorEl.textContent || '') : '';

            // solo mostrar si repartidor vacío y estado pendiente
            if(!(String(estadoVal).indexOf('pendiente') !== -1 && (!repartidorVal || String(repartidorVal).trim()===''))){
                return;
            }

            // crear botón en object-tools
            var tools = document.querySelector('.object-tools');
            if(!tools) return;
            var li = document.createElement('li');
            var a = document.createElement('a');
            a.className = 'button';
            a.href = '#';
            a.textContent = 'Tomar pedido';
            a.style.marginRight = '8px';
            a.addEventListener('click', function(ev){
                ev.preventDefault();
                if(!confirm('¿Deseas tomar este pedido?')) return;
                var csr = getCookie('csrftoken');
                fetch('/pedidos/tomar_pedido/' + id + '/', {
                    method: 'POST',
                    headers: {
                        'X-CSRFToken': csr,
                        'Accept': 'application/json',
                        'Content-Type': 'application/json'
                    },
                    credentials: 'same-origin',
                    body: '{}'
                }).then(function(res){
                    if(!res.ok) throw res;
                    return res.json();
                }).then(function(json){
                    if(json && json.ok){
                        alert('Pedido asignado a ti.');
                        window.location.reload();
                    } else {
                        alert('No se pudo asignar el pedido.');
                    }
                }).catch(function(err){
                    err.text && err.text().then(function(t){ try{ alert('Error: '+t); }catch(e){} });
                });
            });
            li.appendChild(a);
            // insert at beginning of tools
            if(tools.firstChild) tools.insertBefore(li, tools.firstChild);
            else tools.appendChild(li);
        }catch(e){ /* no romper admin */ }
    }

    function bindInlineClaim(){
        try{
            var btn = document.getElementById('claim-btn');
            if(!btn) return;
            var id = btn.getAttribute('data-pk');
            btn.addEventListener('click', function(ev){
                ev.preventDefault();
                if(!confirm('¿Deseas tomar este pedido?')) return;
                var csr = getCookie('csrftoken');
                fetch('/pedidos/tomar_pedido/' + id + '/', {
                    method: 'POST',
                    headers: {
                        'X-CSRFToken': csr,
                        'Accept': 'application/json',
                        'Content-Type': 'application/json'
                    },
                    credentials: 'same-origin',
                    body: '{}'
                }).then(function(res){
                    if(!res.ok) throw res;
                    return res.json();
                }).then(function(json){
                    if(json && json.ok){
                        alert('Pedido asignado a ti.');
                        window.location.reload();
                    } else {
                        alert('No se pudo asignar el pedido.');
                    }
                }).catch(function(err){
                    err.text && err.text().then(function(t){ try{ alert('Error: '+t); }catch(e){} });
                });
            });
        }catch(e){}
    }

    if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', function(){ initClaimButton(); bindInlineClaim(); });
    else { initClaimButton(); bindInlineClaim(); }
})();
