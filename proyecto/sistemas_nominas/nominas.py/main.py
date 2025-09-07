import json
import os
from abc import ABC, abstractmethod
from typing import List, Dict
from functools import reduce

# ============================================
# CLASES ABSTRACTAS
# ============================================
class ICrud(ABC):
    @abstractmethod
    def crear(self):
        pass
    
    @abstractmethod
    def leer(self):
        pass
    
    @abstractmethod
    def actualizar(self, cedula):
        pass
    
    @abstractmethod
    def eliminar(self, cedula):
        pass

# ============================================
# DECORADORES
# ============================================
def validar(func):
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            print(f"Error: {e}")
            return None
    return wrapper

# ============================================
# MANEJO DE ARCHIVOS
# ============================================
class Archivo:
    def __init__(self, nombre):
        self.nombre = nombre
        if not os.path.exists(nombre):
            self.guardar([])
    
    def leer(self):
        with open(self.nombre, 'r') as f:
            return json.load(f)
    
    def guardar(self, datos):
        with open(self.nombre, 'w') as f:
            json.dump(datos, f, indent=2)

# ============================================
# CLASES PRINCIPALES
# ============================================
class Empleado:
    def __init__(self, cedula, nombre, sueldo, departamento, cargo):
        self.cedula = cedula
        self.nombre = nombre
        self.sueldo = float(sueldo)
        self.departamento = departamento
        self.cargo = cargo
    
    def to_dict(self):
        return {
            "cedula": self.cedula,
            "nombre": self.nombre,
            "sueldo": self.sueldo,
            "departamento": self.departamento,
            "cargo": self.cargo
        }

class DetalleNomina:
    def __init__(self, empleado):
        self.empleado = empleado
        self.sueldo = empleado.sueldo
        self.bono = 50.0  # Bono fijo
        self.ingresos = self.sueldo + self.bono
        self.iess = round(self.sueldo * 0.0945, 2)  # 9.45%
        self.prestamo = 20.0  # Préstamo fijo
        self.descuentos = self.iess + self.prestamo
        self.neto = self.ingresos - self.descuentos

class Nomina:
    def __init__(self, mes):
        self.mes = mes
        self.detalles = []
        self.total_ingresos = 0
        self.total_descuentos = 0
        self.total_neto = 0
    
    # Clase anidada para estadísticas
    class Estadisticas:
        def __init__(self, nomina):
            self.nomina = nomina
        
        def calcular(self):
            if not self.nomina.detalles:
                return "No hay datos"
            
            # Función anidada
            def promedios():
                sueldos = [d.sueldo for d in self.nomina.detalles]
                return sum(sueldos) / len(sueldos)
            
            # Programación funcional
            total_empleados = len(self.nomina.detalles)
            
            # map - extraer netos
            netos = list(map(lambda d: d.neto, self.nomina.detalles))
            
            # filter - empleados con sueldo alto
            altos = list(filter(lambda d: d.sueldo > 1000, self.nomina.detalles))
            
            # reduce - sumar netos
            total_neto = reduce(lambda a, b: a + b.neto, self.nomina.detalles, 0)
            
            # max/min
            mayor = max(self.nomina.detalles, key=lambda d: d.neto)
            menor = min(self.nomina.detalles, key=lambda d: d.neto)
            
            # comprehension - departamentos
            departamentos = {d.empleado.departamento for d in self.nomina.detalles}
            
            return {
                "empleados": total_empleados,
                "promedio_sueldo": round(promedios(), 2),
                "total_neto": round(total_neto, 2),
                "empleados_sueldo_alto": len(altos),
                "mayor_neto": f"{mayor.empleado.nombre}: ${mayor.neto}",
                "menor_neto": f"{menor.empleado.nombre}: ${menor.neto}",
                "departamentos": list(departamentos)
            }
    
    def agregar_empleado(self, empleado):
        detalle = DetalleNomina(empleado)
        self.detalles.append(detalle)
        self.actualizar_totales()
    
    def actualizar_totales(self):
        self.total_ingresos = sum(d.ingresos for d in self.detalles)
        self.total_descuentos = sum(d.descuentos for d in self.detalles)
        self.total_neto = sum(d.neto for d in self.detalles)
    
    def obtener_estadisticas(self):
        return self.Estadisticas(self)

# ============================================
# CRUD EMPLEADOS
# ============================================
class CrudEmpleados(ICrud):
    def __init__(self):
        self.archivo = Archivo("empleados.json")
    
    @validar
    def crear(self):
        print("\n--- CREAR EMPLEADO ---")
        cedula = input("Cédula: ")
        nombre = input("Nombre: ")
        sueldo = float(input("Sueldo: "))
        departamento = input("Departamento: ")
        cargo = input("Cargo: ")
        
        empleado = Empleado(cedula, nombre, sueldo, departamento, cargo)
        empleados = self.archivo.leer()
        empleados.append(empleado.to_dict())
        self.archivo.guardar(empleados)
        print("✓ Empleado creado")
    
    def leer(self):
        empleados = self.archivo.leer()
        if not empleados:
            print("No hay empleados")
            return
        
        print("\n--- LISTA DE EMPLEADOS ---")
        for emp in empleados:
            print(f"{emp['nombre']} - {emp['departamento']} - ${emp['sueldo']}")
    
    def actualizar(self, cedula):
        empleados = self.archivo.leer()
        for i, emp in enumerate(empleados):
            if emp['cedula'] == cedula:
                print(f"Actualizando: {emp['nombre']}")
                nombre = input("Nuevo nombre (Enter=mantener): ") or emp['nombre']
                sueldo = input("Nuevo sueldo (Enter=mantener): ") or emp['sueldo']
                
                emp['nombre'] = nombre
                emp['sueldo'] = float(sueldo)
                empleados[i] = emp
                self.archivo.guardar(empleados)
                print("✓ Empleado actualizado")
                return
        print("Empleado no encontrado")
    
    def eliminar(self, cedula):
        empleados = self.archivo.leer()
        nuevos = [emp for emp in empleados if emp['cedula'] != cedula]
        if len(nuevos) < len(empleados):
            self.archivo.guardar(nuevos)
            print("✓ Empleado eliminado")
        else:
            print("Empleado no encontrado")

# ============================================
# GENERADOR DE NÓMINAS
# ============================================
class GeneradorNomina:
    def __init__(self):
        self.crud = CrudEmpleados()
    
    def generar(self, mes):
        empleados_data = self.crud.archivo.leer()
        if not empleados_data:
            print("No hay empleados")
            return None
        
        nomina = Nomina(mes)
        
        for emp_data in empleados_data:
            empleado = Empleado(
                emp_data['cedula'],
                emp_data['nombre'],
                emp_data['sueldo'],
                emp_data['departamento'],
                emp_data['cargo']
            )
            nomina.agregar_empleado(empleado)
        
        # Guardar nómina
        archivo_nomina = Archivo(f"nomina_{mes}.json")
        datos_nomina = {
            "mes": mes,
            "total_ingresos": nomina.total_ingresos,
            "total_descuentos": nomina.total_descuentos,
            "total_neto": nomina.total_neto,
            "detalles": [
                {
                    "nombre": d.empleado.nombre,
                    "sueldo": d.sueldo,
                    "bono": d.bono,
                    "iess": d.iess,
                    "prestamo": d.prestamo,
                    "neto": d.neto
                }
                for d in nomina.detalles
            ]
        }
        archivo_nomina.guardar([datos_nomina])
        print(f"✓ Nómina {mes} generada")
        return nomina

# ============================================
# SISTEMA PRINCIPAL
# ============================================
def menu_principal():
    print("\n=== SISTEMA DE NÓMINAS ===")
    print("1. Empleados")
    print("2. Generar Nómina") 
    print("3. Ver Nómina")
    print("4. Estadísticas")
    print("5. Salir")

def menu_empleados():
    print("\n=== EMPLEADOS ===")
    print("1. Crear")
    print("2. Ver todos")
    print("3. Actualizar")
    print("4. Eliminar")
    print("5. Volver")

def main():
    crud = CrudEmpleados()
    generador = GeneradorNomina()
    
    while True:
        menu_principal()
        opcion = input("Opción: ")
        
        if opcion == "1":
            # Menú empleados
            while True:
                menu_empleados()
                sub = input("Opción: ")
                
                if sub == "1":
                    crud.crear()
                elif sub == "2":
                    crud.leer()
                elif sub == "3":
                    cedula = input("Cédula: ")
                    crud.actualizar(cedula)
                elif sub == "4":
                    cedula = input("Cédula: ")
                    crud.eliminar(cedula)
                elif sub == "5":
                    break
                
                input("Enter para continuar...")
        
        elif opcion == "2":
            # Generar nómina
            mes = input("Mes (YYYYMM): ")
            nomina = generador.generar(mes)
            if nomina:
                print(f"Total empleados: {len(nomina.detalles)}")
                print(f"Total neto: ${nomina.total_neto:.2f}")
        
        elif opcion == "3":
            # Ver nómina
            mes = input("Mes (YYYYMM): ")
            try:
                archivo = Archivo(f"nomina_{mes}.json")
                nomina_data = archivo.leer()[0]
                print(f"\nNÓMINA {mes}")
                print("-" * 50)
                for det in nomina_data['detalles']:
                    print(f"{det['nombre']}: ${det['neto']:.2f}")
                print("-" * 50)
                print(f"TOTAL: ${nomina_data['total_neto']:.2f}")
            except:
                print("Nómina no encontrada")
        
        elif opcion == "4":
            # Estadísticas
            mes = input("Mes (YYYYMM): ")
            nomina = generador.generar(mes)
            if nomina:
                stats = nomina.obtener_estadisticas().calcular()
                print("\nESTADÍSTICAS:")
                for clave, valor in stats.items():
                    print(f"{clave}: {valor}")
        
        elif opcion == "5":
            print("¡Adiós!")
            break
        
        input("\nEnter para continuar...")

if __name__ == "__main__":
    main()