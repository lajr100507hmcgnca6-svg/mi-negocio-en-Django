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
