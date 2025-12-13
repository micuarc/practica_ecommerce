(function(){
    function formatPrice(num){
        if(!num) return '$0';
        var n = parseInt(num,10)||0;
        var s = String(Math.abs(n));
        var groups = [];
        while(s.length>3){
            groups.unshift(s.slice(-3));
            s = s.slice(0,-3);
        }
        if(s) groups.unshift(s);
        var out = '$' + groups.join('.');
        return n<0?('-'+out):out;
    }

    function updateRow(select){
        var row = select.closest('tr') || select.closest('.inline-related');
        if(!row) return;
        var qtyInput = row.querySelector('input[name$="-cantidad"]');
        var cantidad = qtyInput? (parseInt(qtyInput.value,10)||0) : 0;
        var opt = select.options[select.selectedIndex];
        var precio = 0;
        // Intentar obtener precio/stock desde dataset del option
        var stockVal = 0;
        try{
            if(opt && opt.dataset && opt.dataset.precio){
                precio = parseInt(opt.dataset.precio,10)||0;
            }
            if(opt && opt.dataset && opt.dataset.stock){
                stockVal = parseInt(opt.dataset.stock,10)||0;
            }
        }catch(e){ precio = 0; stockVal = 0 }

        // Si no hay precio en el option, consultar endpoint admin para ese producto
        function applyValues(p, s){
            var subtotal = (parseInt(p,10)||0) * cantidad;
            try{ var precioCell = row.querySelector('.field-precio'); if(precioCell) precioCell.textContent = formatPrice(p); }catch(e){}
            try{ var subtotalCell = row.querySelector('.field-subtotal'); if(subtotalCell) subtotalCell.textContent = formatPrice(subtotal); }catch(e){}
            try{ var stockCell = row.querySelector('.field-stock'); if(stockCell){ var rd = stockCell.querySelector('.readonly'); if(rd) rd.textContent = String(s); else stockCell.textContent = String(s); } }catch(e){}
            try{ updateParentTotals(); }catch(e){}
        }

        if((!precio || precio === 0) && opt && opt.value){
            // cache en window para evitar múltiples fetches
            window._PEDIDOS_CACHE = window._PEDIDOS_CACHE || {};
            if(window._PEDIDOS_CACHE[opt.value]){
                var cached = window._PEDIDOS_CACHE[opt.value];
                precio = cached.precio || 0;
                stockVal = cached.stock || 0;
                applyValues(precio, stockVal);
            } else {
                // fetch al endpoint admin por producto
                try{
                    fetch('/pedidos/admin-product-info/' + opt.value + '/').then(function(res){
                        if(!res.ok) return null; return res.json();
                    }).then(function(json){
                        if(!json) return;
                        precio = parseInt(json.precio||0,10)||0;
                        stockVal = parseInt(json.stock||0,10)||0;
                        window._PEDIDOS_CACHE[opt.value] = {precio: precio, stock: stockVal};
                        applyValues(precio, stockVal);
                    }).catch(function(){ applyValues(0,0); });
                }catch(e){ applyValues(0,0); }
            }
            return;
        }
        var subtotal = precio * cantidad;
        applyValues(precio, stockVal);
        try{ updateParentTotals(); }catch(e){}
    }

    function init(){
        // intentar cargar stocks en vivo desde el endpoint admin
        try{
            fetch('/pedidos/admin-product-stocks/').then(function(res){
                if(!res.ok) return null;
                return res.json();
            }).then(function(json){
                if(json) window.PRODUCT_STOCKS = json;
                // una vez cargados los stocks, refrescar todas las filas
                var selects = document.querySelectorAll('select[name$="-producto"]');
                selects.forEach(function(s){ try{ updateRow(s); }catch(e){} });
            }).catch(function(){ /* ignore */});
        }catch(e){}

        // attach to existing selects
        var selects = document.querySelectorAll('select[name$="-producto"]');
        selects.forEach(function(s){
            try{ updateRow(s); }catch(e){}
            s.addEventListener('change', function(){ updateRow(s); });
            var row = s.closest('tr') || s.closest('.inline-related');
            if(row){
                var qty = row.querySelector('input[name$="-cantidad"]');
                if(qty){ qty.addEventListener('input', function(){ updateRow(s); }); }
            }
        });

        // observe DOM to catch newly added inlines (add another product)
        var container = document.body;
        var mo = new MutationObserver(function(m){
            m.forEach(function(rec){
                rec.addedNodes.forEach(function(node){
                    if(!(node instanceof HTMLElement)) return;
                    var newSelects = node.querySelectorAll && node.querySelectorAll('select[name$="-producto"]');
                    if(newSelects && newSelects.length){
                        newSelects.forEach(function(ns){
                            try{ updateRow(ns); }catch(e){}
                            ns.addEventListener('change', function(){ updateRow(ns); });
                            var row = ns.closest('tr') || ns.closest('.inline-related');
                            if(row){
                                var qty = row.querySelector('input[name$="-cantidad"]');
                                if(qty){ qty.addEventListener('input', function(){ updateRow(ns); }); }
                            }
                        });
                    }
                });
            });
        });
        mo.observe(container, {childList:true, subtree:true});
    }

    // Parse CLP formatted string like "$23.900" -> integer 23900
    function parseClpToInt(s){
        if(s === null || s === undefined) return 0;
        try{
            // remove anything that's not digit
            var digits = String(s).replace(/[^0-9]/g, '');
            if(!digits) return 0;
            return parseInt(digits,10)||0;
        }catch(e){ return 0; }
    }

    // Recalcula y actualiza los campos readonly del pedido: subtotal_items y total
    function updateParentTotals(){
        try{
            // sumar subtotales de cada fila
            var subtotal = 0;
            var subtotalCells = document.querySelectorAll('.field-subtotal');
            subtotalCells.forEach(function(cell){
                var txt = '';
                var rd = cell.querySelector('.readonly');
                if(rd) txt = rd.textContent; else txt = cell.textContent;
                subtotal += parseClpToInt(txt);
            });

            // Calcular envío usando la función pura expuesta por pedido_zona.js
            var envioVal = 0;
            var envioInput = document.querySelector('#id_envio');
            try{
                var zonaSelect = document.querySelector('#id_zona');
                var zonaVal = zonaSelect? zonaSelect.value : null;
                if(window.computeEnvioForZona){
                    var computed = window.computeEnvioForZona(zonaVal, subtotal);
                    if(envioInput){
                        if(computed === null){ envioInput.value = ''; }
                        else { envioInput.value = String(parseInt(computed||0,10)); }
                    }
                    // permitir que updateEnvioFromSubtotal actualice el helptext/visual
                    try{ if(window.updateEnvioFromSubtotal) window.updateEnvioFromSubtotal(subtotal); }catch(e){}
                }
            }catch(e){}
            // leer envio (numero) desde #id_envio actualizado
            if(envioInput){
                var v = envioInput.value || '';
                envioVal = parseInt(String(v).replace(/[^0-9]/g,''),10)||0;
            }

            // calcular total usando el envio ya actualizado
            var total = subtotal + (envioVal || 0);

            // actualizar readonly subtotal_items
            var subtotalField = document.querySelector('.field-subtotal_items');
            if(subtotalField){
                var rd = subtotalField.querySelector('.readonly');
                var display = '';
                // formatear CLP simple
                function fmt(n){ if(n==null) n=0; return '$' + String(n).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); }
                display = fmt(subtotal);
                if(rd) rd.textContent = display; else subtotalField.textContent = display;
            }

            // actualizar readonly total
            var totalField = document.querySelector('.field-total');
            if(totalField){
                var rd2 = totalField.querySelector('.readonly');
                var display2 = '';
                display2 = '$' + String(total).replace(/\B(?=(\d{3})+(?!\d))/g, '.');
                if(rd2) rd2.textContent = display2; else totalField.textContent = display2;
            }
        }catch(e){ /* ignore errors to avoid breaking admin */ }
    }

    // ensure parent totals update whenever envio changes
    function bindParentTriggers(){
        var envioInput = document.querySelector('#id_envio');
        if(envioInput) envioInput.addEventListener('input', updateParentTotals);
    }

    if(document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
    // bind totals update after init
    try{ if(document.readyState !== 'loading') bindParentTriggers(); else document.addEventListener('DOMContentLoaded', bindParentTriggers); }catch(e){}
})();
