' MASTER TRADING DASHBOARD - Enhanced Excel VBA Import Macro
' This macro automatically imports all CSV files and creates advanced analytics
' Save this as an Excel macro-enabled workbook (.xlsm)

Sub ImportTradingDashboardData()
    ' Enhanced import with error handling and analytics
    On Error GoTo ErrorHandler

    Dim csvFolder As String
    Dim fileName As String
    Dim sheetName As String
    Dim ws As Worksheet
    Dim importCount As Integer
    Dim startTime As Double
    Dim endTime As Double

    startTime = Timer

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
    Application.Calculation = xlCalculationManual

    importCount = 0

    ' Delete existing sheets (except Dashboard and Instructions)
    For Each ws In ThisWorkbook.Worksheets
        If ws.Name <> "Dashboard" And ws.Name <> "Instructions" Then
            ws.Delete
        End If
    Next ws

    ' Import each CSV file with enhanced processing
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

        ' Import CSV data with enhanced processing
        ImportCSVEnhanced csvFolder & fileName, sheetName
        importCount = importCount + 1

        fileName = Dir
    Loop

    ' Create enhanced dashboard summary
    CreateEnhancedDashboard

    ' Add advanced analytics
    AddAdvancedAnalytics

    ' Format all sheets
    FormatAllSheets

    Application.ScreenUpdating = True
    Application.DisplayAlerts = True
    Application.Calculation = xlCalculationAutomatic

    endTime = Timer

    MsgBox "Successfully imported " & importCount & " data files in " & _
           Format(endTime - startTime, "0.00") & " seconds!" & vbNewLine & vbNewLine & _
           "Enhanced dashboard with analytics created.", vbInformation

    Exit Sub

ErrorHandler:
    Application.ScreenUpdating = True
    Application.DisplayAlerts = True
    Application.Calculation = xlCalculationAutomatic
    MsgBox "Error importing data: " & Err.Description, vbCritical
End Sub

Sub ImportCSVEnhanced(filePath As String, sheetName As String)
    ' Enhanced CSV import with data validation
    Dim ws As Worksheet
    Dim lastRow As Long
    Dim lastCol As Long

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

    ' Add data validation and formatting
    lastRow = ws.Cells(ws.Rows.Count, 1).End(xlUp).Row
    lastCol = ws.Cells(1, ws.Columns.Count).End(xlToLeft).Column

    ' Add filters
    If lastRow > 1 Then
        ws.Range(ws.Cells(1, 1), ws.Cells(lastRow, lastCol)).AutoFilter
    End If

    ' Format headers
    With ws.Range(ws.Cells(1, 1), ws.Cells(1, lastCol))
        .Font.Bold = True
        .Interior.Color = RGB(68, 114, 196)
        .Font.Color = RGB(255, 255, 255)
        .Borders.LineStyle = xlContinuous
    End With
End Sub

Sub CreateEnhancedDashboard()
    ' Create comprehensive dashboard with advanced metrics
    Dim ws As Worksheet
    Dim positionsWs As Worksheet
    Dim accountWs As Worksheet
    Dim analyticsWs As Worksheet
    Dim marketWs As Worksheet
    Dim technicalWs As Worksheet

    On Error Resume Next
    Set ws = ThisWorkbook.Sheets("Dashboard")
    If ws Is Nothing Then
        Set ws = ThisWorkbook.Sheets.Add(Before:=ThisWorkbook.Sheets(1))
        ws.Name = "Dashboard"
    End If
    On Error GoTo 0

    ws.Cells.Clear

    ' Title and timestamp
    ws.Range("A1").Value = "MASTER TRADING DASHBOARD"
    ws.Range("A1").Font.Size = 18
    ws.Range("A1").Font.Bold = True
    ws.Range("A1").Interior.Color = RGB(0, 32, 96)
    ws.Range("A1").Font.Color = RGB(255, 255, 255)

    ws.Range("A2").Value = "Last Updated: " & Format(Now, "yyyy-mm-dd hh:mm:ss")
    ws.Range("A2").Font.Italic = True
    ws.Range("A2").Font.Color = RGB(128, 128, 128)

    ' Get references to data sheets
    On Error Resume Next
    Set accountWs = ThisWorkbook.Sheets("Account Summary")
    Set positionsWs = ThisWorkbook.Sheets("Positions")
    Set analyticsWs = ThisWorkbook.Sheets("Portfolio Analytics")
    Set marketWs = ThisWorkbook.Sheets("Market Data")
    Set technicalWs = ThisWorkbook.Sheets("Technical Analysis")
    On Error GoTo 0

    ' ACCOUNT OVERVIEW SECTION
    ws.Range("A4").Value = "ACCOUNT OVERVIEW"
    ws.Range("A4").Font.Bold = True
    ws.Range("A4").Font.Size = 14
    ws.Range("A4").Interior.Color = RGB(200, 220, 255)

    If Not accountWs Is Nothing Then
        ' Portfolio Value
        ws.Range("A6").Value = "Portfolio Value:"
        ws.Range("A6").Font.Bold = True
        ws.Range("B6").Value = accountWs.Range("F2").Value
        ws.Range("B6").NumberFormat = "$#,##0.00"
        ws.Range("B6").Font.Size = 12
        ws.Range("B6").Font.Color = RGB(0, 128, 0)

        ' Buying Power
        ws.Range("A7").Value = "Buying Power:"
        ws.Range("A7").Font.Bold = True
        ws.Range("B7").Value = accountWs.Range("E2").Value
        ws.Range("B7").NumberFormat = "$#,##0.00"
        ws.Range("B7").Font.Color = RGB(0, 128, 0)

        ' Cash
        ws.Range("A8").Value = "Cash Available:"
        ws.Range("A8").Font.Bold = True
        ws.Range("B8").Value = accountWs.Range("G2").Value
        ws.Range("B8").NumberFormat = "$#,##0.00"
        ws.Range("B8").Font.Color = RGB(0, 128, 0)

        ' Day Change
        ws.Range("A9").Value = "Day Change:"
        ws.Range("A9").Font.Bold = True
        ws.Range("B9").Value = accountWs.Range("H2").Value
        ws.Range("B9").NumberFormat = "$#,##0.00;-$#,##0.00"
        If Val(ws.Range("B9").Value) >= 0 Then
            ws.Range("B9").Font.Color = RGB(0, 128, 0)
        Else
            ws.Range("B9").Font.Color = RGB(255, 0, 0)
        End If
    End If

    ' PORTFOLIO ANALYTICS SECTION
    ws.Range("D4").Value = "PORTFOLIO ANALYTICS"
    ws.Range("D4").Font.Bold = True
    ws.Range("D4").Font.Size = 14
    ws.Range("D4").Interior.Color = RGB(255, 220, 200)

    If Not analyticsWs Is Nothing Then
        ' Total Positions
        ws.Range("D6").Value = "Total Positions:"
        ws.Range("D6").Font.Bold = True
        ws.Range("E6").Value = analyticsWs.Range("B2").Value
        ws.Range("E6").Font.Size = 12

        ' Total P&L
        ws.Range("D7").Value = "Total P&L:"
        ws.Range("D7").Font.Bold = True
        ws.Range("E7").Value = analyticsWs.Range("D2").Value
        ws.Range("E7").NumberFormat = "$#,##0.00;-$#,##0.00"
        If Val(ws.Range("E7").Value) >= 0 Then
            ws.Range("E7").Font.Color = RGB(0, 128, 0)
        Else
            ws.Range("E7").Font.Color = RGB(255, 0, 0)
        End If

        ' Win Rate
        ws.Range("D8").Value = "Win Rate:"
        ws.Range("D8").Font.Bold = True
        ws.Range("E8").Value = analyticsWs.Range("H2").Value
        ws.Range("E8").NumberFormat = "0.0%"
        ws.Range("E8").Font.Color = RGB(0, 128, 0)

        ' Sharpe Ratio (if available)
        ws.Range("D9").Value = "Sharpe Ratio:"
        ws.Range("D9").Font.Bold = True
        ws.Range("E9").Value = analyticsWs.Range("I2").Value
        ws.Range("E9").NumberFormat = "0.00"
        If Val(ws.Range("E9").Value) > 1 Then
            ws.Range("E9").Font.Color = RGB(0, 128, 0)
        ElseIf Val(ws.Range("E9").Value) < 0 Then
            ws.Range("E9").Font.Color = RGB(255, 0, 0)
        End If
    End If

    ' TOP POSITIONS SECTION
    ws.Range("A11").Value = "TOP POSITIONS (by Market Value)"
    ws.Range("A11").Font.Bold = True
    ws.Range("A11").Font.Size = 14
    ws.Range("A11").Interior.Color = RGB(200, 255, 200)

    If Not positionsWs Is Nothing Then
        ' Sort positions by market value and show top 5
        positionsWs.Range("A1").CurrentRegion.Sort _
            Key1:=positionsWs.Range("F1"), Order1:=xlDescending, Header:=xlYes

        For i = 1 To 5
            If i <= positionsWs.Cells(positionsWs.Rows.Count, 1).End(xlUp).Row - 1 Then
                ' Symbol
                ws.Range("A" & 12 + i).Value = positionsWs.Cells(i + 1, 1).Value
                ws.Range("A" & 12 + i).Font.Bold = True

                ' Market Value
                ws.Range("B" & 12 + i).Value = positionsWs.Cells(i + 1, 6).Value
                ws.Range("B" & 12 + i).NumberFormat = "$#,##0.00"

                ' P&L %
                ws.Range("C" & 12 + i).Value = positionsWs.Cells(i + 1, 8).Value
                ws.Range("C" & 12 + i).NumberFormat = "0.00%"
                If Val(ws.Range("C" & 12 + i).Value) >= 0 Then
                    ws.Range("C" & 12 + i).Font.Color = RGB(0, 128, 0)
                Else
                    ws.Range("C" & 12 + i).Font.Color = RGB(255, 0, 0)
                End If

                ' Current Price
                ws.Range("D" & 12 + i).Value = positionsWs.Cells(i + 1, 4).Value
                ws.Range("D" & 12 + i).NumberFormat = "$#,##0.00"
            End If
        Next i
    End If

    ' MARKET INDICATORS SECTION
    ws.Range("F11").Value = "MARKET INDICATORS"
    ws.Range("F11").Font.Bold = True
    ws.Range("F11").Font.Size = 14
    ws.Range("F11").Interior.Color = RGB(255, 200, 200)

    If Not marketWs Is Nothing And Not technicalWs Is Nothing Then
        ' Get SPY data for market indicators
        Dim spyRow As Long
        spyRow = 2 ' Assuming SPY is in row 2

        ' Market Performance
        ws.Range("F13").Value = "S&P 500 (SPY):"
        ws.Range("F13").Font.Bold = True
        ws.Range("G13").Value = marketWs.Cells(spyRow, 3).Value ' Current Price
        ws.Range("G13").NumberFormat = "$#,##0.00"

        ' RSI
        ws.Range("F14").Value = "Market RSI:"
        ws.Range("F14").Font.Bold = True
        If technicalWs.Cells(spyRow, 2).Value <> "" Then
            ws.Range("G14").Value = technicalWs.Cells(spyRow, 2).Value
            ws.Range("G14").NumberFormat = "0.00"
            If Val(ws.Range("G14").Value) > 70 Then
                ws.Range("G14").Font.Color = RGB(255, 0, 0)
            ElseIf Val(ws.Range("G14").Value) < 30 Then
                ws.Range("G14").Font.Color = RGB(0, 128, 0)
            End If
        End If
    End If

    ' Add borders and formatting
    ws.Range("A4:B9").Borders.LineStyle = xlContinuous
    ws.Range("D4:E9").Borders.LineStyle = xlContinuous
    ws.Range("A11:D17").Borders.LineStyle = xlContinuous
    ws.Range("F11:G14").Borders.LineStyle = xlContinuous

    ' Auto-fit columns
    ws.Columns.AutoFit

    ' Add freeze panes
    ws.Range("A12").Select
    ActiveWindow.FreezePanes = True
End Sub

Sub AddAdvancedAnalytics()
    ' Add advanced analytics and charts
    Dim ws As Worksheet
    Dim chartObj As ChartObject
    Dim positionsWs As Worksheet

    On Error Resume Next
    Set ws = ThisWorkbook.Sheets("Analytics")
    If ws Is Nothing Then
        Set ws = ThisWorkbook.Sheets.Add(After:=ThisWorkbook.Sheets(ThisWorkbook.Sheets.Count))
        ws.Name = "Analytics"
    End If
    On Error GoTo 0

    ws.Cells.Clear

    ' Title
    ws.Range("A1").Value = "ADVANCED ANALYTICS"
    ws.Range("A1").Font.Size = 16
    ws.Range("A1").Font.Bold = True

    ' Get positions data for analysis
    On Error Resume Next
    Set positionsWs = ThisWorkbook.Sheets("Positions")
    On Error GoTo 0

    If Not positionsWs Is Nothing Then
        ' Copy positions data for analysis
        positionsWs.Range("A1:H" & positionsWs.Cells(positionsWs.Rows.Count, 1).End(xlUp).Row).Copy _
            ws.Range("A4")

        ' Add analysis headers
        ws.Range("J1").Value = "PORTFOLIO ANALYSIS"
        ws.Range("J1").Font.Bold = True
        ws.Range("J1").Font.Size = 14

        ' Calculate sector allocation (simplified)
        ws.Range("J3").Value = "Sector Allocation:"
        ws.Range("J3").Font.Bold = True

        ' Add formulas for analysis
        ws.Range("K3").Formula = "=SUMIF(A:A,""Technology"",H:H)"
        ws.Range("K3").NumberFormat = "$#,##0.00"

        ws.Range("J4").Value = "Healthcare:"
        ws.Range("K4").Formula = "=SUMIF(A:A,""Healthcare"",H:H)"
        ws.Range("K4").NumberFormat = "$#,##0.00"

        ws.Range("J5").Value = "Financials:"
        ws.Range("K5").Formula = "=SUMIF(A:A,""Financials"",H:H)"
        ws.Range("K5").NumberFormat = "$#,##0.00"

        ' Risk metrics
        ws.Range("J7").Value = "RISK METRICS"
        ws.Range("J7").Font.Bold = True
        ws.Range("J7").Font.Size = 14

        ws.Range("J8").Value = "Max Position:"
        ws.Range("K8").Formula = "=MAX(H:H)"
        ws.Range("K8").NumberFormat = "$#,##0.00"

        ws.Range("J9").Value = "Min Position:"
        ws.Range("K9").Formula = "=MIN(H:H)"
        ws.Range("K9").NumberFormat = "$#,##0.00"

        ws.Range("J10").Value = "Avg Position:"
        ws.Range("K10").Formula = "=AVERAGE(H:H)"
        ws.Range("K10").NumberFormat = "$#,##0.00"

        ' P&L Analysis
        ws.Range("J12").Value = "P&L ANALYSIS"
        ws.Range("J12").Font.Bold = True
        ws.Range("J12").Font.Size = 14

        ws.Range("J13").Value = "Total P&L:"
        ws.Range("K13").Formula = "=SUM(I:I)"
        ws.Range("K13").NumberFormat = "$#,##0.00"

        ws.Range("J14").Value = "Best Performer:"
        ws.Range("K14").Formula = "=INDEX(A:A,MATCH(MAX(I:I),I:I,0))"
        ws.Range("K14").Font.Color = RGB(0, 128, 0)

        ws.Range("J15").Value = "Worst Performer:"
        ws.Range("K15").Formula = "=INDEX(A:A,MATCH(MIN(I:I),I:I,0))"
        ws.Range("K15").Font.Color = RGB(255, 0, 0)
    End If

    ' Auto-fit columns
    ws.Columns.AutoFit
End Sub

Sub FormatAllSheets()
    ' Apply consistent formatting to all sheets
    Dim ws As Worksheet

    For Each ws In ThisWorkbook.Worksheets
        ' Skip dashboard and instructions
        If ws.Name <> "Dashboard" And ws.Name <> "Instructions" Then
            ' Format headers
            If ws.Cells(1, 1).Value <> "" Then
                With ws.Range(ws.Cells(1, 1), ws.Cells(1, ws.Cells(1, ws.Columns.Count).End(xlToLeft).Column))
                    .Font.Bold = True
                    .Interior.Color = RGB(68, 114, 196)
                    .Font.Color = RGB(255, 255, 255)
                    .Borders.LineStyle = xlContinuous
                End With
            End If

            ' Auto-fit columns
            ws.Columns.AutoFit

            ' Add gridlines
            ws.Activate
            ActiveWindow.DisplayGridlines = True
        End If
    Next ws
End Sub

Sub RefreshAllData()
    ' Refresh all data connections and recalculate
    Application.CalculateFull
    ThisWorkbook.RefreshAll
    MsgBox "All data refreshed and recalculated!", vbInformation
End Sub

Sub ExportToPDF()
    ' Export dashboard to PDF
    Dim fileName As String
    fileName = ThisWorkbook.Path & "\Trading_Dashboard_" & Format(Now, "yyyy-mm-dd_hh-mm") & ".pdf"

    ThisWorkbook.Sheets("Dashboard").ExportAsFixedFormat _
        Type:=xlTypePDF, _
        fileName:=fileName, _
        Quality:=xlQualityStandard, _
        IncludeDocProperties:=True, _
        IgnorePrintAreas:=False, _
        OpenAfterPublish:=True

    MsgBox "Dashboard exported to PDF: " & fileName, vbInformation
End Sub

' Add these to Quick Access Toolbar for easy access:
' 1. ImportTradingDashboardData
' 2. RefreshAllData
' 3. ExportToPDF
