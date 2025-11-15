# from sqlite3 import Row
from asyncore import read
from email import header
from email.headerregistry import ContentTypeHeader
from urllib import response
from pydoc import resolve
from httplib2 import Response
from openpyxl import Workbook
import requests
from openpyxl import load_workbook
import datetime
import schedule
import time
import csv
import fileinput
import paramiko

#converts string to correct dateTime
def converter(dateTime):
    wholeDate=dateTime.replace('-','/').replace('T',' ').split('.')[0][:-3]
    dateOne=wholeDate.split(' ')[0]
    timeOne=wholeDate.split(' ')[1][:5]
    dm =datetime.datetime.strptime(dateOne,'%Y/%m/%d').strftime('%d/%m/%y')
    tm=datetime.datetime.strptime(timeOne,'%H:%M').strftime('%H:%M')
    completeDate = dateOne+' '+timeOne
    completeDate=datetime.datetime.strptime(completeDate,'%Y/%m/%d %H:%M')
    return(completeDate)

#prints the remaining size to be uploaded 
def printTotals(transferred, toBeTransferred):
    print ("Transferred: {0}\tOut of: {1}".format(transferred, toBeTransferred))




#function that makes the connection to influx database, 
#saves the data to a csv file
#uploads files via FTP
def job():
    print("Starting...")
    url='https://162.55.172.244:8086/query?db=tail_screw_20'
    values=[] 
    headers = {
    'Content-Type': 'application/x-www-form-urlencoded',
    }
    params = {
    'db': 'tail_screw_20',
    }
    data ='q=select "time","T(C)",/RH/ from PM_histo where time > now() - 1h order by time desc'
    # WHERE time >= \'2022-05-13T14:00:00Z\' and time <= \'2022-05-13T14:10:00Z\'
    # "time","T(C)"
    print("Connecting to the Database...")
    response = requests.get(url=url, params=data, headers=headers,verify=False)
    res=response.json()
    #opens file to write the csv data
    f = open('data.csv', 'w',newline='',encoding='utf-8')
    writer = csv.writer(f)
    print("Importing to Excel...")
    header=['time         ,      RH(%),   TC']
    writer.writerow(header)
    #writes the csv data to file
    for columns in res['results'][0]['series'][0]['values']:
        row = str(converter(columns[0]))+","+str(columns[1])+","+str(columns[2])
        writer.writerow([row])
    f.close()
    #opens the file and removes unwanted " (quotes)
    with fileinput.FileInput("data.csv", inplace=True, backup='.bak') as file:
        for line in file:
            print(line.replace('"', ''), end='')

    print("Data saved to .CSV file...")
    print("Uploading...")
    #creating log file
    paramiko.util.log_to_file("paramiko.log")
    #preparing connection
    host,port = "83.212.72.140",22
    transport = paramiko.Transport((host,port))
    username,password = "nounou","FrieslandCampina!"
    transport.connect(None,username,password)
    #making the connection
    sftp = paramiko.SFTPClient.from_transport(transport)
    #path to put the file on server
    filepath = "/var/www/html/data/data.csv"
    #path of file at local machine
    localpath = "data.csv"
    #Uploads file
    sftp.put(localpath,filepath,callback=printTotals)
    # Closes the connection
    if sftp: sftp.close()
    if transport: transport.close()
    
    print("Done!")

#Main function 
if __name__ == "__main__":

    #runs the Job for the first time
    job()
    #schedules the  job to run every 10 minutes
    schedule.every(10).minutes.do(job)
    #Enters Infinite loop
    while True:
        try:
            print("Waiting...")
            schedule.run_pending()
            time.sleep(1)
            jobRun=jobRun+1
        except:
            pass