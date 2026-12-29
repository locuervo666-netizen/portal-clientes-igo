LOGIN_CSS = """
<style>
[data-testid="stSidebar"] { display: none; }
header { display: none !important; }
[data-testid="stAppViewContainer"] {
    background: linear-gradient(135deg, #edf5fb 0%, #f8fafc 55%, #e8f5f2 100%) !important;
    font-family: 'Inter', sans-serif;
}
.block-container {
    max-width: 1050px !important;
    padding: 12vh 24px 48px !important;
}
div.st-key-login_layout {
    overflow: hidden;
    border: 1px solid #dce8f1;
    border-radius: 24px;
    background: #ffffff;
    box-shadow: 0 24px 65px rgba(16, 36, 90, 0.13);
}
div.st-key-login_layout [data-testid="stHorizontalBlock"] {
    gap: 0 !important;
}
div.st-key-login_brand {
    min-height: 520px;
    padding: 150px 42px 48px;
    background: linear-gradient(145deg, #10245a 0%, #164795 55%, #0e8fc6 100%);
}
.login-brand-label {
    color: #a9e8e4;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}
.login-brand-title {
    margin-top: 12px;
    color: #ffffff;
    font-size: 32px;
    font-weight: 750;
    line-height: 1.2;
}
.login-brand-description {
    margin-top: 16px;
    color: #dceeff;
    font-size: 15px;
    line-height: 1.6;
}
div.st-key-login_layout [data-testid="stForm"] {
    min-height: 520px;
    padding: 36px 48px 44px;
    border: none;
    background: #ffffff;
}
.login-form-title {
    color: #10245a;
    font-size: 30px;
    font-weight: 750;
    line-height: 1.2;
    text-align: center;
}
.login-form-description {
    margin: 8px 0 20px;
    color: #64748b;
    font-size: 14px;
    line-height: 1.5;
}
div.st-key-login_layout [data-testid="stTextInput"] label {
    color: #253858;
    font-weight: 600;
}
div.st-key-login_layout [data-baseweb="input"] {
    border: 1px solid #d6e0ea;
    border-radius: 10px;
    background: #f8fafc;
}
div.st-key-login_layout [data-baseweb="input"]:focus-within {
    border-color: #2563eb;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.12);
}
div.st-key-login_layout [data-testid="stFormSubmitButton"] button {
    min-height: 46px;
    border: none;
    border-radius: 10px;
    background: linear-gradient(135deg, #0ea5e9 0%, #2563eb 100%);
    color: #ffffff;
    font-weight: 700;
}
div.st-key-login_layout [data-testid="stFormSubmitButton"] button:hover {
    background: linear-gradient(135deg, #0284c7 0%, #1d4ed8 100%);
    color: #ffffff;
}
@media (max-width: 767px) {
    .block-container {
        padding: 20px 16px 32px !important;
    }
    div.st-key-login_layout [data-testid="stHorizontalBlock"] {
        flex-direction: column !important;
    }
    div.st-key-login_layout [data-testid="stColumn"] {
        width: 100% !important;
        min-width: 100% !important;
    }
    div.st-key-login_brand {
        min-height: 0;
        padding: 30px 26px;
    }
    .login-brand-title { font-size: 25px; }
    div.st-key-login_layout [data-testid="stForm"] {
        min-height: 0;
        padding: 32px 26px 36px;
    }
    .login-form-title { font-size: 26px; }
}
</style>
"""
