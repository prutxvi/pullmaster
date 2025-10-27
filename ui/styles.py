def get_stylesheet():
    return """
    QMainWindow {
        background-color: #1e1e1e;
        color: #ffffff;
    }
    
    #title {
        font-size: 24px;
        font-weight: bold;
        color: #00d4ff;
        padding: 20px;
        text-align: center;
    }
    
    QGroupBox {
        font-size: 14px;
        font-weight: bold;
        color: #00d4ff;
        border: 2px solid #333;
        border-radius: 8px;
        margin: 10px 0px;
        padding-top: 10px;
    }
    
    QGroupBox::title {
        subcontrol-origin: margin;
        left: 10px;
        padding: 0 5px 0 5px;
    }
    
    #statLabel {
        font-size: 16px;
        padding: 8px;
        background-color: #2d2d2d;
        border-radius: 5px;
        margin: 2px;
    }
    
    #feedbackLabel {
        font-size: 14px;
        padding: 10px;
        background-color: #2d4a2d;
        border-radius: 5px;
        color: #90EE90;
    }
    
    #aiSuggestionLabel {
        font-size: 13px;
        padding: 10px;
        background-color: #4a2d4a;
        border-radius: 5px;
        color: #DDA0DD;
    }
    
    QPushButton {
        background-color: #00d4ff;
        color: #1e1e1e;
        border: none;
        padding: 12px;
        font-size: 14px;
        font-weight: bold;
        border-radius: 6px;
        margin: 5px;
    }
    
    QPushButton:hover {
        background-color: #00b8e6;
    }
    
    QPushButton:pressed {
        background-color: #0099cc;
    }
    
    #videoPanel {
        background-color: #2d2d2d;
        border-radius: 10px;
        margin: 10px;
    }
    
    #controlPanel {
        background-color: #252525;
        border-radius: 10px;
        margin: 10px;
    }
    """
