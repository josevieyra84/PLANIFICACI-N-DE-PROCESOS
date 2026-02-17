import random
import time
import os
import msvcrt

class Proceso:
    def __init__(self, pid):
        self.pid = pid
        self.operacion = self.generar_operacion()
        self.tiempo_maximo_estimado = random.randint(7, 18)
        self.tiempo_llegada = 0
        self.tiempo_finalizacion = 0
        self.tiempo_retorno = 0
        self.tiempo_respuesta = 0
        self.tiempo_espera = 0
        self.tiempo_servicio = 0
        self.tiempo_restante = self.tiempo_maximo_estimado
        self.tiempo_bloqueado = 0
        self.resultado = None
        self.estado = "Nuevo"
        self.tipo_terminacion = None

    def generar_operacion(self):
        operadores = ['+', '-', '*', '/']
        operador = random.choice(operadores)
        
        if operador == '+':
            a, b = random.randint(1, 100), random.randint(1, 100)
            return f"{a} + {b}"
        elif operador == '-':
            a, b = random.randint(1, 100), random.randint(1, 100)
            return f"{a} - {b}"
        elif operador == '*':
            a, b = random.randint(1, 100), random.randint(1, 100)
            return f"{a} * {b}"
        elif operador == '/':
            a = random.randint(1, 100)
            b = random.randint(1, 100)
            while b == 0:
                b = random.randint(1, 100)
            return f"{a} / {b}"

    def calcular_resultado(self):
        try:
            return eval(self.operacion)
        except ZeroDivisionError:
            return "Error: División por cero"
        except Exception:
            return "Error: Error aritmético"

class PlanificadorProcesos:
    def __init__(self, num_procesos, quantum):
        self.num_procesos_total = num_procesos
        self.num_procesos_generados = num_procesos
        self.cola_nuevos = []
        self.cola_listos = []
        self.cola_bloqueados = []
        self.procesos_terminados = []
        self.todos_procesos = []
        self.proceso_actual = None
        self.reloj = 0
        self.max_procesos_memoria = 3
        self.pausado = False
        self.finalizar = False
        self.quantum = quantum
        self.quantum_restante = quantum

        self.generar_procesos()

    def generar_procesos(self):
        for i in range(self.num_procesos_total):
            proceso = Proceso(i + 1)
            self.cola_nuevos.append(proceso)
            self.todos_procesos.append(proceso)

    def generar_nuevo_proceso(self):
        self.num_procesos_generados += 1
        proceso = Proceso(self.num_procesos_generados)
        self.cola_nuevos.append(proceso)
        self.todos_procesos.append(proceso)

    def admitir_proceso(self):
        while len(self.cola_listos) < self.max_procesos_memoria and self.cola_nuevos:
            proceso = self.cola_nuevos.pop(0)
            proceso.estado = "Listo"
            proceso.tiempo_llegada = self.reloj
            self.cola_listos.append(proceso)

    def manejar_interrupcion(self):
        if self.proceso_actual:
            self.proceso_actual.estado = "Bloqueado"
            self.proceso_actual.tiempo_bloqueado = 9
            self.cola_bloqueados.append(self.proceso_actual)
            self.proceso_actual = None
            self.quantum_restante = self.quantum

    def manejar_error(self):
        if self.proceso_actual:
            self.proceso_actual.estado = "Terminado"
            self.proceso_actual.tiempo_finalizacion = self.reloj
            self.proceso_actual.resultado = "Error"
            self.proceso_actual.tipo_terminacion = "Error"
            self.procesos_terminados.append(self.proceso_actual)
            self.proceso_actual = None
            self.quantum_restante = self.quantum

    def actualizar_procesos_bloqueados(self):
        for proceso in self.cola_bloqueados[:]:
            proceso.tiempo_bloqueado -= 1
            if proceso.tiempo_bloqueado <= 0:
                self.cola_bloqueados.remove(proceso)
                proceso.estado = "Listo"
                self.cola_listos.append(proceso)

    def mostrar_tabla_procesos(self):
        print("\n--- TABLA DE PROCESOS (BCP) ---")
        for proceso in self.todos_procesos:
            print(f"\nPID: {proceso.pid}")
            print(f"Estado: {proceso.estado}")
            
            if proceso.estado == "Nuevo":
                print("Campos nulos (proceso nuevo)")
            elif proceso.estado == "Terminado":
                print(f"Tipo de Terminación: {proceso.tipo_terminacion or 'Normal'}")
            
            print(f"Operación: {proceso.operacion if proceso.operacion else 'N/A'}")
            print(f"Resultado: {proceso.resultado if proceso.resultado else 'N/A'}")
            
            print(f"Tiempo de Llegada: {proceso.tiempo_llegada}")
            print(f"Tiempo de Finalización: {proceso.tiempo_finalizacion if proceso.tiempo_finalizacion > 0 else 'N/A'}")
            print(f"Tiempo de Retorno: {proceso.tiempo_retorno if proceso.tiempo_retorno > 0 else 'N/A'}")
            
            print(f"Tiempo de Espera: {proceso.tiempo_espera}")
            print(f"Tiempo de Servicio: {proceso.tiempo_servicio}")
            print(f"Tiempo Restante en CPU: {proceso.tiempo_restante}")
            print(f"Tiempo de Respuesta: {proceso.tiempo_respuesta if proceso.tiempo_respuesta > 0 else 'N/A'}")
            
            if proceso.estado == "Bloqueado":
                print(f"Tiempo Restante Bloqueado: {proceso.tiempo_bloqueado}")

        print("\n--- PRESIONE C PARA CONTINUAR --- \n")

    def ejecutar_planificador(self):
        while (not self.finalizar and 
               (self.cola_nuevos or self.cola_listos or 
                self.cola_bloqueados or self.proceso_actual)):
            
            if msvcrt.kbhit():
                try:
                    tecla = msvcrt.getch().decode('utf-8', errors='ignore').lower()
                    
                    if tecla == 'e':
                        self.manejar_interrupcion()
                        print("\n--- PROCESO INTERRUMPIDO - ENVIADO A BLOQUEADOS ---")
                        time.sleep(2)
                    elif tecla == 'w':
                        self.manejar_error()
                        print("\n--- PROCESO TERMINADO POR ERROR ---")
                        time.sleep(2)
                    elif tecla == 'p':
                        self.pausado = True
                        print("\n--- SIMULACIÓN PAUSADA ---")
                        print("\n--- PRESIONE C, N o B --- \n")
                    elif tecla == 'c':
                        if self.pausado:
                            self.pausado = False
                            print("\n--- SIMULACIÓN REANUDADA ---")
                    elif tecla == 'n':
                        self.generar_nuevo_proceso()
                        print("\n--- NUEVO PROCESO GENERADO ---")
                        print("\n--- PRESIONE C PARA CONTINUAR --- \n")
                    elif tecla == 'b':
                        self.pausado = True
                        self.mostrar_tabla_procesos()
                    elif tecla == '\x1b':
                        self.finalizar = True
                        break
                except Exception as e:
                    print(f"Error al leer tecla: {e}")
                    time.sleep(2)

            if not self.pausado:
                os.system('cls' if os.name == 'nt' else 'clear')
                
                self.admitir_proceso()
                self.actualizar_procesos_bloqueados()

                if not self.proceso_actual and self.cola_listos:
                    self.proceso_actual = self.cola_listos.pop(0)
                    self.proceso_actual.estado = "Ejecución"
                    self.quantum_restante = self.quantum
                    
                    if self.proceso_actual.tiempo_respuesta == 0:
                        self.proceso_actual.tiempo_respuesta = self.reloj - self.proceso_actual.tiempo_llegada

                if self.proceso_actual:
                    # Actualizar tiempo de espera para procesos en cola de listos
                    for proceso in self.cola_listos:
                        proceso.tiempo_espera += 1

                    # Procesar el proceso actual
                    self.proceso_actual.tiempo_restante -= 1
                    self.proceso_actual.tiempo_servicio += 1
                    self.quantum_restante -= 1

                    # Verificar si el proceso ha terminado
                    if self.proceso_actual.tiempo_restante <= 0:
                        self.proceso_actual.estado = "Terminado"
                        self.proceso_actual.resultado = self.proceso_actual.calcular_resultado()
                        self.proceso_actual.tiempo_finalizacion = self.reloj
                        self.proceso_actual.tiempo_retorno = self.proceso_actual.tiempo_finalizacion - self.proceso_actual.tiempo_llegada
                        self.proceso_actual.tipo_terminacion = "Normal"
                        self.procesos_terminados.append(self.proceso_actual)
                        self.proceso_actual = None
                        self.quantum_restante = self.quantum
                    # Verificar si se agotó el quantum
                    elif self.quantum_restante <= 0:
                        print(f"\n--- QUANTUM AGOTADO PARA PROCESO {self.proceso_actual.pid} - ENVIADO A COLA DE LISTOS ---")
                        time.sleep(2)
                        self.proceso_actual.estado = "Listo"
                        self.cola_listos.append(self.proceso_actual)
                        self.proceso_actual = None
                        self.quantum_restante = self.quantum

                print("\nPresione:")
                print("E - Interrupción")
                print("W - Error")
                print("P - Pausar")
                print("---- PARA LAS SIGUIENTES TECLAS, PRESIONE P ----")
                print("N - Nuevo Proceso")
                print("B - Tabla de Procesos")
                print("C - Continuar")

                self.mostrar_estado()
                self.reloj += 1
                time.sleep(1)

    def mostrar_estado(self):
        print(f"\nReloj: {self.reloj}")
        print(f"Quantum: {self.quantum}")
        print(f"Procesos en Estado Nuevo: {len(self.cola_nuevos)}")

        print("\nCola de Listos (Carrusel Round Robin):")
        if self.cola_listos:
            for i, p in enumerate(self.cola_listos):
                print(f"{i+1}. PID: {p.pid}, Tiempo Máximo Estimado: {p.tiempo_maximo_estimado}, Tiempo Restante: {p.tiempo_restante}")
            print("\n" + "→ " * len(self.cola_listos) + " [Avance del carrusel]")
        else:
            print("(Vacía)")

        print("\nProceso en Ejecución:")
        if self.proceso_actual:
            print(f"PID: {self.proceso_actual.pid}")
            print(f"Operación: {self.proceso_actual.operacion}")
            print(f"Tiempo Máximo Estimado: {self.proceso_actual.tiempo_maximo_estimado}")
            print(f"Tiempo Ejecutado: {self.proceso_actual.tiempo_servicio}")
            print(f"Tiempo Restante: {self.proceso_actual.tiempo_restante}")
            print(f"Quantum Restante: {self.quantum_restante} de {self.quantum}")
            print(f"Quantum utilizado: {self.quantum - self.quantum_restante} [{self.quantum_restante * '□' + (self.quantum - self.quantum_restante) * '■'}]")
        else:
            print("(Ninguno en ejecución)")

        print("\nCola de Bloqueados:")
        if self.cola_bloqueados:
            for p in self.cola_bloqueados:
                print(f"PID: {p.pid}, Tiempo Bloqueado: {p.tiempo_bloqueado} de 9")
        else:
            print("(Vacía)")

        print("\nProcesos Terminados:")
        if self.procesos_terminados:
            for p in self.procesos_terminados:
                print(f"PID: {p.pid}, Operación: {p.operacion}, Resultado: {p.resultado}")
        else:
            print("(Ninguno terminado)")

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    print("=" * 60)
    print("      SIMULADOR DE PLANIFICACIÓN DE PROCESOS ROUND ROBIN")
    print("=" * 60)
    print("\nEl algoritmo Round Robin asigna un quantum de tiempo a cada proceso")
    print("y lo desaloja cuando se agota, enviándolo al final de la cola.")
    print("\nControles:")
    print("- E: Interrumpir proceso (enviarlo a bloqueados)")
    print("- W: Terminar proceso con error")
    print("- P: Pausar simulación")
    print("- C: Continuar simulación")
    print("- N: Generar nuevo proceso")
    print("- B: Mostrar tabla de procesos (BCP)")
    print("=" * 60)
    
    try:
        num_procesos = int(input("\nIngrese el número de procesos iniciales: "))
        if num_procesos <= 0:
            print("El número de procesos debe ser positivo. Usando 5 por defecto.")
            num_procesos = 5
            
        quantum = int(input("Ingrese el valor del quantum: "))
        if quantum <= 0:
            print("El quantum debe ser positivo. Usando 3 por defecto.")
            quantum = 3
        
        print("\nIniciando simulación...")
        time.sleep(1)
        
        planificador = PlanificadorProcesos(num_procesos, quantum)
        planificador.ejecutar_planificador()

        print("\nSimulación finalizada")
        print("\nDetalles Finales de los Procesos:")
        planificador.mostrar_tabla_procesos()
    except ValueError:
        print("Error: Por favor ingrese números enteros válidos.")
    except Exception as e:
        print(f"Error inesperado: {e}")

if __name__ == "__main__":
    main()