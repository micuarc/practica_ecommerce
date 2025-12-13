(function(){
    // Mapa simple zona -> tarifa (en CLP)
    const zonaMap = {
        'concepcion_centro': 2000,
        'concepcion_otros': 2500,
        'talcahuano_hualpen': 3000,
        'sanpedro_chiguayante': 3500,
        'coronel_penco': 4000,
        'lota_tome': 5000,
        'retiro_tienda': 0,
        // 'otras_regiones' manejado como envío por pagar: dejamos campo vacío
        'otras_regiones': ''
    };

    // Ahora `setEnvioForZona` admite subtotal para aplicar umbrales de envío gratis.
    function setEnvioForZona(zona, subtotalInt){
        const envioInput = document.querySelector('#id_envio');
        if (!envioInput) return;
        subtotalInt = parseInt(subtotalInt||0,10)||0;
        const envio_gratis_concepcion = 34990;
        const envio_gratis_otras = 58990;

        // zonas especiales
        if(zona === 'otras_regiones'){
            // otras regiones: por pagar por defecto, gratis si subtotal >= 58.990
            if(subtotalInt >= envio_gratis_otras){
                envioInput.value = 0;
            } else {
                envioInput.value = '';
            }
            return;
        }

        if(zona === 'retiro_tienda'){
            envioInput.value = 0;
            return;
        }

        // para zonas locales, tarifa fija, pero gratis si subtotal supera umbral local
        const tarifa = zonaMap[zona];
        if(tarifa === undefined || tarifa === ''){
            envioInput.value = '';
            return;
        }
        if(subtotalInt >= envio_gratis_concepcion){
            envioInput.value = 0;
        } else {
            envioInput.value = tarifa;
        }
    }

    // Actualiza el help text de envio mostrando 'Por pagar' o 'Envío gratis'
    function updateEnvioHelp(subtotalInt){
        try{
            var help = document.querySelector('#id_envio_helptext');
            var envioInput = document.querySelector('#id_envio');
            var zonaSelect = document.querySelector('#id_zona');
            if(!help || !envioInput) return;
            var zona = zonaSelect? zonaSelect.value : '';

            // limpiar contenido previo (mantener la explicación básica)
            var base = 'Calculado automáticamente según la zona y el subtotal.';
            // crear o reutilizar un span visual
            var extra = help.querySelector('.envio-visual');
            if(!extra){
                extra = document.createElement('div');
                extra.className = 'envio-visual';
                extra.style.fontWeight = '600';
                extra.style.marginTop = '6px';
                help.appendChild(extra);
            }

            // si el campo envio está vacío y la zona es 'otras_regiones' -> Por pagar
            if((envioInput.value === '' || envioInput.value === null) && zona === 'otras_regiones'){
                extra.textContent = 'Por pagar';
                extra.style.color = '#f39c12';
            } else if(envioInput.value === '0' || envioInput.value === 0){
                extra.textContent = 'Envío gratis';
                extra.style.color = '#27ae60';
            } else {
                // No mostrar el valor numérico: solo limpiar el texto.
                extra.textContent = '';
            }
        }catch(e){ /* ignore */ }
    }

    // función pública que puede ser llamada desde el otro script
    window.updateEnvioFromSubtotal = function(subtotalInt){
        try{
            var zonaSelect = document.querySelector('#id_zona');
            if(zonaSelect) setEnvioForZona(zonaSelect.value, subtotalInt);
            updateEnvioHelp(subtotalInt);
        }catch(e){}
    };

    // función pura que devuelve el monto de envío (0 o integer) o null para "por pagar"
    window.computeEnvioForZona = function(zona, subtotalInt){
        try{
            subtotalInt = parseInt(subtotalInt||0,10)||0;
            var envio_gratis_concepcion = 34990;
            var envio_gratis_otras = 58990;
            if(zona === 'otras_regiones'){
                if(subtotalInt >= envio_gratis_otras) return 0;
                return null; // por pagar
            }
            if(zona === 'retiro_tienda') return 0;
            var tarifa = zonaMap[zona];
            if(tarifa === undefined || tarifa === '') return null;
            if(subtotalInt >= envio_gratis_concepcion) return 0;
            return tarifa;
        }catch(e){ return null; }
    };

    document.addEventListener('DOMContentLoaded', function(){
        const zonaSelect = document.querySelector('#id_zona');
        if (zonaSelect){
            // inicializar acorde al valor actual (intentar leer subtotal actual mostrado)
            var displayedSubtotal = 0;
            try{
                var subField = document.querySelector('.field-subtotal_items');
                if(subField){
                    var rd = subField.querySelector('.readonly');
                    var txt = rd? rd.textContent : subField.textContent;
                    displayedSubtotal = parseInt(String(txt||'').replace(/[^0-9]/g,''),10)||0;
                }
            }catch(e){ displayedSubtotal = 0; }
            setEnvioForZona(zonaSelect.value, displayedSubtotal);
            zonaSelect.addEventListener('change', function(){
                // al cambiar zona, re-evaluar con subtotal actual
                var subNow = 0;
                try{ var sf = document.querySelector('.field-subtotal_items'); if(sf){ var r = sf.querySelector('.readonly'); var t = r? r.textContent : sf.textContent; subNow = parseInt(String(t||'').replace(/[^0-9]/g,''),10)||0; } }catch(e){ subNow = 0; }
                setEnvioForZona(this.value, subNow);
                try{ window.updateEnvioFromSubtotal && window.updateEnvioFromSubtotal(subNow); }catch(e){}
            });
        }
        // inicializar help text con subtotal actual
        try{
            var sf2 = document.querySelector('.field-subtotal_items');
            var ds = 0;
            if(sf2){ var r2 = sf2.querySelector('.readonly'); var t2 = r2? r2.textContent : sf2.textContent; ds = parseInt(String(t2||'').replace(/[^0-9]/g,''),10)||0; }
            window.updateEnvioFromSubtotal && window.updateEnvioFromSubtotal(ds);
        }catch(e){}
    });
})();
