import pymysql

# Django espera el driver mysqlclient; PyMySQL lo sustituye sin tener que compilar nada
pymysql.install_as_MySQLdb()
