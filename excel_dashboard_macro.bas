' MASTER TRADING DASHBOARD - Excel VBA Import Macro
' This macro automatically imports all CSV files from the trading_dashboard_csv folder
' Save this as an Excel macro-enabled workbook (.xlsm)

Sub ImportTradingDashboardData()
    ' Import all trading dashboard CSV files
    On Error GoTo ErrorHandler

    Dim csvFolder As String
    Dim fileName As String
    Dim sheetName As String
    Dim ws As Worksheet
    Dim importCount As Integer

    ' Set the CSV folder path (adjust if needed)
    csvFolder = ThisWorkbook.Path & "\trading_dashboard_csv\"

    ' Check if folder exists
    If Dir(csvFolder, vbDirectory) = "" Then
        MsgBox "CSV folder not found: " & csvFolder & vbNewLine & vbNewLine & _
               "Please run the dashboard generator first:" & vbNewLine & _
               "python master_trading_dashboard_csv.py", vbExclamation
        Exit Sub
    End If

    Application.ScreenUpdating = False
    Application.DisplayAlerts = False

    importCount = 0

    ' Delete existing sheets (except this one)
    For Each ws In ThisWorkbook.Worksheets
        If ws.Name <> "Dashboard" And ws.Name <> "Instructions" Then
            ws.Delete
        End If
    Next ws

    ' Import each CSV file
    fileName = Dir(csvFolder & "*.csv")
    Do While fileName <> ""
        ' Determine sheet name from filename
        Select Case fileName
            Case "account_summary.csv": sheetName = "Account Summary"
            Case "positions_detailed.csv": sheetName = "Positions"
            Case "orders_history.csv": sheetName = "Orders History"
            Case "market_data.csv": sheetName = "Market Data"
            Case "technical_indicators.csv": sheetName = "Technical Analysis"
            Case "news_sentiment.csv": sheetName = "News & Sentiment"
            Case "options_data.csv": sheetName = "Options Data"
            Case "crypto_data.csv": sheetName = "Crypto Data"
            Case "portfolio_analytics.csv": sheetName = "Portfolio Analytics"
            Case Else: sheetName = Left(fileName, Len(fileName) - 4) ' Remove .csv
        End Select

        ' Import CSV data
        ImportCSV csvFolder & fileName, sheetName
        importCount = importCount + 1

        fileName = Dir
    Loop

    ' Create dashboard summary
    CreateDashboardSummary

    Application.ScreenUpdating = True
    Application.DisplayAlerts = True

    MsgBox "Successfully imported " & importCount & " data files!" & vbNewLine & vbNewLine & _
           "Dashboard updated with latest trading data.", vbInformation

    Exit Sub

ErrorHandler:
    Application.ScreenUpdating = True
    Application.DisplayAlerts = True
    MsgBox "Error importing data: " & Err.Description, vbCritical
End Sub

Sub ImportCSV(filePath As String, sheetName As String)
    ' Import CSV file to specified sheet
    Dim ws As Worksheet

    ' Create or clear sheet
    On Error Resume Next
    Set ws = ThisWorkbook.Sheets(sheetName)
    If ws Is Nothing Then
        Set ws = ThisWorkbook.Sheets.Add(After:=ThisWorkbook.Sheets(ThisWorkbook.Sheets.Count))
        ws.Name = sheetName
    Else
        ws.Cells.Clear
    End If
    On Error GoTo 0

    ' Import CSV
    With ws.QueryTables.Add(Connection:="TEXT;" & filePath, Destination:=ws.Range("A1"))
        .TextFileParseType = xlDelimited
        .TextFileCommaDelimiter = True
        .TextFileStartRow = 4 ' Skip metadata lines
        .Refresh BackgroundQuery:=False
        .Delete ' Remove query table, keep data
    End With
End Sub

Sub CreateDashboardSummary()
    ' Create summary dashboard with key metrics
    Dim ws As Worksheet
    Dim positionsWs As Worksheet
    Dim accountWs As Worksheet
    Dim analyticsWs As Worksheet

    On Error Resume Next
    Set ws = ThisWorkbook.Sheets("Dashboard")
    If ws Is Nothing Then
        Set ws = ThisWorkbook.Sheets.Add(Before:=ThisWorkbook.Sheets(1))
        ws.Name = "Dashboard"
    End If
    On Error GoTo 0

    ws.Cells.Clear

    ' Title
    ws.Range("A1").Value = "MASTER TRADING DASHBOARD"
    ws.Range("A1").Font.Size = 16
    ws.Range("A1").Font.Bold = True

    ws.Range("A2").Value = "Last Updated: " & Format(Now, "yyyy-mm-dd hh:mm:ss")
    ws.Range("A2").Font.Italic = True

    ' Get data from other sheets
    On Error Resume Next
    Set accountWs = ThisWorkbook.Sheets("Account Summary")
    Set positionsWs = ThisWorkbook.Sheets("Positions")
    Set analyticsWs = ThisWorkbook.Sheets("Portfolio Analytics")

    ' Account Summary
    ws.Range("A4").Value = "ACCOUNT SUMMARY"
    ws.Range("A4").Font.Bold = True
    ws.Range("A4").Interior.Color = RGB(200, 220, 255)

    If Not accountWs Is Nothing Then
        ws.Range("A5").Value = "Portfolio Value:"
        ws.Range("B5").Value = accountWs.Range("F2").Value ' Portfolio Value
        ws.Range("B5").NumberFormat = "$#,##0.00"

        ws.Range("A6").Value = "Buying Power:"
        ws.Range("B6").Value = accountWs.Range("E2").Value ' Buying Power
        ws.Range("B6").NumberFormat = "$#,##0.00"

        ws.Range("A7").Value = "Cash:"
        ws.Range("B7").Value = accountWs.Range("G2").Value ' Cash
        ws.Range("B7").NumberFormat = "$#,##0.00"
    End If

    ' Portfolio Analytics
    ws.Range("A9").Value = "PORTFOLIO ANALYTICS"
    ws.Range("A9").Font.Bold = True
    ws.Range("A9").Interior.Color = RGB(255, 220, 200)

    If Not analyticsWs Is Nothing Then
        ws.Range("A10").Value = "Total Positions:"
        ws.Range("B10").Value = analyticsWs.Range("B2").Value

        ws.Range("A11").Value = "Total P&L:"
        ws.Range("B11").Value = analyticsWs.Range("D2").Value
        ws.Range("B11").NumberFormat = "$#,##0.00"

        ws.Range("A12").Value = "Win Rate:"
        ws.Range("B12").Value = analyticsWs.Range("H2").Value
        ws.Range("B12").NumberFormat = "0.0%"

        ws.Range("A13").Value = "Winning Positions:"
        ws.Range("B13").Value = analyticsWs.Range("F2").Value

        ws.Range("A14").Value = "Losing Positions:"
        ws.Range("B14").Value = analyticsWs.Range("G2").Value
    End If

    ' Top Positions
    ws.Range("A16").Value = "TOP POSITIONS (by Market Value)"
    ws.Range("A16").Font.Bold = True
    ws.Range("A16").Interior.Color = RGB(200, 255, 200)

    If Not positionsWs Is Nothing Then
        ' Sort positions by market value and show top 5
        positionsWs.Range("A1").CurrentRegion.Sort _
            Key1:=positionsWs.Range("F1"), Order1:=xlDescending, Header:=xlYes

        For i = 1 To 5
            If i <= positionsWs.Cells(positionsWs.Rows.Count, 1).End(xlUp).Row - 1 Then
                ws.Range("A" & 16 + i).Value = positionsWs.Cells(i + 1, 1).Value ' Symbol
                ws.Range("B" & 16 + i).Value = positionsWs.Cells(i + 1, 6).Value ' Market Value
                ws.Range("B" & 16 + i).NumberFormat = "$#,##0.00"
                ws.Range("C" & 16 + i).Value = positionsWs.Cells(i + 1, 8).Value ' P&L %
                ws.Range("C" & 16 + i).NumberFormat = "0.00%"
            End If
        Next i
    End If

    ' Auto-fit columns
    ws.Columns.AutoFit

    ' Add borders
    ws.Range("A4:B7").Borders.LineStyle = xlContinuous
    ws.Range("A9:B14").Borders.LineStyle = xlContinuous
    ws.Range("A16:C21").Borders.LineStyle = xlContinuous

End Sub

Sub RefreshAllData()
    ' Refresh all data connections and recalculate
    Application.CalculateFull
    MsgBox "All data refreshed and recalculated!", vbInformation
End Sub

' Add this to the Quick Access Toolbar for easy access
' Right-click QAT -> Customize Quick Access Toolbar -> Choose commands from: Macros
