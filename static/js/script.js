document.addEventListener('DOMContentLoaded', function () {
    // Preenchimento automático da "Data de Preenchimento" com a data atual
    const dataInput = document.getElementById('data_preenchimento');
    if (dataInput && !dataInput.value) {
        const hoje = new Date();
        const dia = String(hoje.getDate()).padStart(2, '0');
        const mes = String(hoje.getMonth() + 1).padStart(2, '0');
        const ano = hoje.getFullYear();
        dataInput.value = `${ano}-${mes}-${dia}`;
    }

    // Calcula a idade com base na "Data de Nascimento"
    const dataNascimento = document.getElementById('data_nascimento');
    const idadeInput = document.getElementById('idade');
    if (dataNascimento && idadeInput) {
        const calculateAge = () => {
            const hoje = new Date();
            const nascimento = new Date(dataNascimento.value);
            let idade = hoje.getFullYear() - nascimento.getFullYear();
            const m = hoje.getMonth() - nascimento.getMonth();
            if (m < 0 || (m === 0 && hoje.getDate() < nascimento.getDate())) {
                idade--;
            }
            idadeInput.value = isNaN(idade) || idade < 0 ? '' : idade;
        };
        dataNascimento.addEventListener('change', calculateAge);
        calculateAge();
    }

    // Sincroniza "Nome" com "Assinatura do Cliente"
    const nomeInput = document.getElementById('nome');
    const assinaturaInput = document.getElementById('assinatura_cliente');
    if (nomeInput && assinaturaInput) {
        nomeInput.addEventListener('input', function () {
            assinaturaInput.value = nomeInput.value;
        });
    }

    // Formata o número de telefone (padrão brasileiro)
    const telInput = document.getElementById('telefone');
    if (telInput) {
        telInput.addEventListener('input', function () {
            let value = this.value.replace(/\D/g, '');
            value = value.slice(0, 11);
            if (value.length === 11) {
                value = value.replace(/^(\d{2})(\d{5})(\d{4})$/, '($1) $2-$3');
            } else if (value.length === 10) {
                value = value.replace(/^(\d{2})(\d{4})(\d{4})$/, '($1) $2-$3');
            } else if (value.length > 5) {
                value = value.replace(/^(\d{2})(\d{4,5})$/, '($1) $2');
            } else if (value.length > 2) {
                value = value.replace(/^(\d{2})$/, '($1) ');
            } else if (value.length > 0) {
                value = `(${value}`;
            }
            this.value = value;
        });
    }

    // Formata o CPF
    const cpfInput = document.getElementById('cpf');
    if (cpfInput) {
        cpfInput.addEventListener('input', function () {
            let value = this.value.replace(/\D/g, '');
            value = value.slice(0, 11);
            if (value.length > 9) {
                value = value.replace(/^(\d{3})(\d{3})(\d{3})(\d{2})$/, '$1.$2.$3-$4');
            } else if (value.length > 6) {
                value = value.replace(/^(\d{3})(\d{3})(\d{3})$/, '$1.$2.$3');
            } else if (value.length > 3) {
                value = value.replace(/^(\d{3})(\d{3})$/, '$1.$2');
            }
            this.value = value;
        });
    }

    // Lógica para o formulário de seleção de cliente
    document.getElementById('cliente_id').addEventListener('change', function() {
        var clienteId = this.value;
        var link = document.getElementById('linkFichaCliente');
        if(clienteId) {
            link.href = '/ficha_cliente/' + clienteId; // ajuste a rota conforme seu app.py
            link.style.pointerEvents = 'auto';
            link.style.opacity = 1;
        } else {
            link.href = '#';
            link.style.pointerEvents = 'none';
            link.style.opacity = 0.5;
        }
    });

    {% for i in range(1, 10) %}
        document.getElementById('imagem{{i}}').addEventListener('change', function(event) {
        const preview = document.getElementById('preview{{i}}');
        const file = event.target.files[0];
        if(file) {
            preview.src = URL.createObjectURL(file);
            preview.style.display = 'block';
        } else {
            preview.src = '#';
            preview.style.display = 'none';
        }
        });
    {% endfor %}


});
