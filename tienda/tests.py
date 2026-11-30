from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Categoria, Cliente, Producto


class TiendaTests(TestCase):
    def setUp(self):
        self.categoria = Categoria.objects.create(nombre='General')
        self.producto = Producto.objects.create(
            nombre='Prueba',
            precio='25.50',
            stock=3,
            categoria=self.categoria,
        )
        self.usuario = User.objects.create_user(
            username='admin',
            password='clave-segura',
        )
        self.cliente = Cliente.objects.create(
            nombre='Ana Pérez',
            email='ana@example.com',
            telefono='5551234567',
            direccion='Calle Principal 123',
        )

    def test_inicio_muestra_producto_activo(self):
        response = self.client.get(reverse('inicio'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Prueba')

    def test_crud_protegido_por_login(self):
        response = self.client.get(reverse('lista_clientes'))

        self.assertRedirects(response, f"{reverse('login')}?next={reverse('lista_clientes')}")

    def test_dashboard_calcula_valor_del_inventario(self):
        self.client.force_login(self.usuario)

        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '$76.50')

    def test_producto_no_admite_stock_negativo(self):
        self.client.force_login(self.usuario)
        response = self.client.post(
            reverse('crear_producto'),
            {
                'nombre': 'Producto invalido',
                'descripcion': '',
                'precio': '10.00',
                'stock': '-1',
                'categoria': self.categoria.pk,
                'activo': 'on',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Asegúrese de que este valor sea mayor o igual a 0')
        self.assertFalse(Producto.objects.filter(nombre='Producto invalido').exists())

    def test_cliente_se_crea_y_aparece_en_la_lista(self):
        self.client.force_login(self.usuario)

        response = self.client.post(
            reverse('crear_cliente'),
            {
                'nombre': '  Luis García  ',
                'email': 'luis@example.com',
                'telefono': '5557654321',
                'direccion': 'Avenida Centro 45',
            },
        )

        self.assertRedirects(response, reverse('lista_clientes'))
        cliente = Cliente.objects.get(email='luis@example.com')
        self.assertEqual(cliente.nombre, 'Luis García')

        response = self.client.get(reverse('lista_clientes'))
        self.assertContains(response, 'Luis García')

    def test_cliente_se_edita_correctamente(self):
        self.client.force_login(self.usuario)

        response = self.client.post(
            reverse('editar_cliente', args=[self.cliente.pk]),
            {
                'nombre': 'Ana Pérez Actualizada',
                'email': 'ana.nueva@example.com',
                'telefono': '5559999999',
                'direccion': 'Nueva dirección 99',
            },
        )

        self.assertRedirects(response, reverse('lista_clientes'))
        self.cliente.refresh_from_db()
        self.assertEqual(self.cliente.nombre, 'Ana Pérez Actualizada')
        self.assertEqual(self.cliente.email, 'ana.nueva@example.com')

    def test_cliente_se_elimina_correctamente(self):
        self.client.force_login(self.usuario)

        response = self.client.post(
            reverse('eliminar_cliente', args=[self.cliente.pk])
        )

        self.assertRedirects(response, reverse('lista_clientes'))
        self.assertFalse(Cliente.objects.filter(pk=self.cliente.pk).exists())

    def test_cliente_rechaza_campos_vacios(self):
        self.client.force_login(self.usuario)

        response = self.client.post(
            reverse('crear_cliente'),
            {
                'nombre': '   ',
                'email': 'correo-invalido',
                'telefono': '   ',
                'direccion': '   ',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Ingrese el nombre del cliente.')
        self.assertContains(response, 'Ingrese el teléfono del cliente.')
        self.assertContains(response, 'Ingrese la dirección del cliente.')
