import os
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# Lista de estudiantes evaluados en la sesión actual
estudiantes = []


def evaluar_estudiante(nombre, medio_ciclo, fin_ciclo, asistencia, recuperacion=None):
    # Evaluar asistencia (< 75 reprueba por faltas)
    if asistencia < 75:
        return {
            "nombre": nombre,
            "medio_ciclo": medio_ciclo,
            "fin_ciclo": fin_ciclo,
            "asistencia": asistencia,
            "promedio_ciclo": "-",
            "recuperacion": "-",
            "promedio_final": "-",
            "mensaje": "El estudiante reprueba por faltas",
            "estado": "reprobado",
        }

    promedio_ciclo = round((medio_ciclo + fin_ciclo) / 2, 2)

    # Evaluar si reprueba por notas (< 4)
    if promedio_ciclo < 4:
        return {
            "nombre": nombre,
            "medio_ciclo": medio_ciclo,
            "fin_ciclo": fin_ciclo,
            "asistencia": asistencia,
            "promedio_ciclo": promedio_ciclo,
            "recuperacion": "-",
            "promedio_final": promedio_ciclo,
            "mensaje": "El estudiante reprueba por notas",
            "estado": "reprobado",
        }

    # Evaluar si aprueba directamente (>= 7)
    if promedio_ciclo >= 7:
        return {
            "nombre": nombre,
            "medio_ciclo": medio_ciclo,
            "fin_ciclo": fin_ciclo,
            "asistencia": asistencia,
            "promedio_ciclo": promedio_ciclo,
            "recuperacion": "-",
            "promedio_final": promedio_ciclo,
            "mensaje": "El estudiante aprueba con notas de medio ciclo y fin de ciclo",
            "estado": "aprobado",
        }

    # Promedio entre 4 y menor a 7: requiere nota de recuperación
    if recuperacion is None:
        return {
            "requiere_recuperacion": True,
            "nombre": nombre,
            "medio_ciclo": medio_ciclo,
            "fin_ciclo": fin_ciclo,
            "asistencia": asistencia,
            "promedio_ciclo": promedio_ciclo,
            "mensaje": "El estudiante debe dar la prueba de recuperación",
        }

    promedio_recuperacion = round((promedio_ciclo + recuperacion) / 2, 2)

    if promedio_recuperacion >= 7:
        return {
            "nombre": nombre,
            "medio_ciclo": medio_ciclo,
            "fin_ciclo": fin_ciclo,
            "asistencia": asistencia,
            "promedio_ciclo": promedio_ciclo,
            "recuperacion": recuperacion,
            "promedio_final": promedio_recuperacion,
            "mensaje": "El estudiante aprueba con el examen de recuperación",
            "estado": "aprobado",
        }
    else:
        return {
            "nombre": nombre,
            "medio_ciclo": medio_ciclo,
            "fin_ciclo": fin_ciclo,
            "asistencia": asistencia,
            "promedio_ciclo": promedio_ciclo,
            "recuperacion": recuperacion,
            "promedio_final": promedio_recuperacion,
            "mensaje": "El estudiante reprueba por notas con el examen de recuperación",
            "estado": "reprobado",
        }


@app.route("/", methods=["GET", "POST"])
def index():
    pendiente_recuperacion = None

    if request.method == "POST":
        accion = request.form.get("accion")

        if accion == "limpiar":
            estudiantes.clear()
            return redirect(url_for("index"))

        nombre = request.form.get("nombre", "").strip()
        medio_ciclo = float(request.form.get("medio_ciclo", 0))
        fin_ciclo = float(request.form.get("fin_ciclo", 0))
        asistencia = float(request.form.get("asistencia", 0))
        recup_texto = request.form.get("recuperacion", "").strip()
        recuperacion = float(recup_texto) if recup_texto != "" else None

        resultado = evaluar_estudiante(
            nombre, medio_ciclo, fin_ciclo, asistencia, recuperacion
        )

        if resultado.get("requiere_recuperacion"):
            pendiente_recuperacion = resultado
        else:
            estudiantes.append(resultado)
            return redirect(url_for("index"))

    total = len(estudiantes)
    aprobados = sum(1 for e in estudiantes if e["estado"] == "aprobado")
    reprobados = sum(1 for e in estudiantes if e["estado"] == "reprobado")

    return render_template(
        "index.html",
        estudiantes=estudiantes,
        total=total,
        aprobados=aprobados,
        reprobados=reprobados,
        pendiente=pendiente_recuperacion,
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
