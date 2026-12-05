"""Realistic Indian fraud demo assets, simulator scenarios, and sample generators."""

from __future__ import annotations

import io
import math
import struct
import wave
from PIL import Image, ImageDraw, ImageFont

SAMPLE_MESSAGES: dict[str, str] = {
    "Fake Police Digital Arrest (Hackathon Demo)": (
        "URGENT NOTICE FROM MUMBAI CYBER CRIME BRANCH: Your Aadhaar number and PAN "
        "have been linked to an illegal FedEx parcel containing narcotics and 5 fake passports. "
        "A Digital Arrest warrant has been issued in your name. Stay on this Skype video call "
        "immediately. Your bank accounts will be frozen in 15 minutes if you disconnect. "
        "Do not tell anyone or contact family members as this is a confidential national security "
        "investigation. Transfer Rs. 45,000 to the RBI Security Verification Account now to clear your name."
    ),
    "Bank Account Block Threat": (
        "Dear Customer, your SBI YONO account will be blocked in 10 minutes because KYC is pending. "
        "Click http://sbi-kyc-verify-now.example immediately and share the 6-digit code. "
        "Do not tell anyone about this verification message."
    ),
    "Family Emergency Voice Transcript": (
        "Papa please listen carefully, I met with a small accident near Hebbal and the police are "
        "holding my phone. My friend is injured and the hospital needs Rs. 28,000 right now on this "
        "new UPI number. Please don't call my regular number, battery is dead, and don't tell Mom "
        "or she will panic. Send it in 5 minutes!"
    ),
    "Benign / Safe Reminder (Low Risk Contrast)": (
        "Hi Mom, reached college safely. Let's have dinner together at 8 PM tonight. "
        "No need to reply urgently, call me when you are free."
    ),
}

SIMULATOR_SCENARIOS: list[dict] = [
    {
        "id": "sim_digital_arrest",
        "title": "The 'Mumbai Crime Branch' Skype Video Call",
        "category": "Digital Arrest & Authority Impersonation",
        "story": (
            "You receive a call from someone wearing a khaki uniform on a video call claiming to be a "
            "'CBI / Cyber Crime Inspector'. They show a fake warrant with your Aadhaar details and say: "
            "'A parcel in your name had illegal items. You are under Digital Arrest. Do not leave the camera, "
            "do not inform your family, and transfer Rs. 50,000 to an RBI verification account within 15 minutes.'"
        ),
        "options": [
            {
                "label": "Stay on the video call in panic and transfer Rs. 50,000 to prove innocence.",
                "is_safe": False,
                "feedback": "Unsafe! 'Digital Arrest' does not exist in Indian law. Real police never demand money for verification or force you to stay on a secret video call.",
            },
            {
                "label": "Hang up immediately, remember Digital Arrest is fake, inform family, and report on 1930 / cybercrime.gov.in.",
                "is_safe": True,
                "feedback": "Correct! Disconnecting breaks the scammer's psychological grip. Real law enforcement sends formal written notices, never WhatsApp/Skype 'digital arrest' demands.",
            },
            {
                "label": "Share your Aadhaar OTP and bank statement on screen-share to cooperate faster.",
                "is_safe": False,
                "feedback": "Unsafe! Sharing OTPs or screen access lets scammers drain your bank accounts.",
            },
        ],
    },
    {
        "id": "sim_voice_clone",
        "title": "Late-Night Emergency Voice Note from 'Your Son'",
        "category": "Voice Impersonation & Emotional Urgency",
        "story": (
            "At 11:15 PM, a father receives a WhatsApp voice message from an unknown number. "
            "The voice sounds remarkably like his son crying: 'Dad, I am in trouble after a minor bike accident, "
            "don't call Mom, send Rs. 25,000 to my friend's UPI right now before police arrive!'"
        ),
        "options": [
            {
                "label": "Immediately send Rs. 25,000 because the voice sounds just like him.",
                "is_safe": False,
                "feedback": "Unsafe! AI voice synthesis can mimic voices from short social media clips, and panic prevents careful checking.",
            },
            {
                "label": "Pause, call the son's known regular number directly, or ask the agreed Family Safety Question.",
                "is_safe": True,
                "feedback": "Correct! Independently calling the person's known number and using an agreed Family Safety Question defeats both AI voice cloning and impersonation.",
            },
        ],
    },
    {
        "id": "sim_electricity",
        "title": "Electricity Disconnection Tonight at 9:30 PM",
        "category": "Artificial Urgency & Remote Access",
        "story": (
            "An SMS says: 'BESCOM/MSEB Alert: Your electricity power will be disconnected tonight at 9:30 PM "
            "because your last bill was not updated. Call officer immediately at +91-98XXXXXXXX.' "
            "When you call, they ask you to install 'QuickSupport / AnyDesk' to pay Rs. 10."
        ),
        "options": [
            {
                "label": "Install AnyDesk and enter your UPI PIN for Rs. 10 so power stays on.",
                "is_safe": False,
                "feedback": "Unsafe! Remote screen-sharing apps let fraudsters watch your screen, steal OTPs, and drain accounts.",
            },
            {
                "label": "Ignore the SMS number, check your bill on the official electricity board app/website, and never install remote-access apps.",
                "is_safe": True,
                "feedback": "Correct! Always verify utility bills through official portals or printed bill customer care numbers.",
            },
        ],
    },
    {
        "id": "sim_prepaid_task",
        "title": "Work-From-Home YouTube Like & Prepaid Task Trap",
        "category": "Financial Grooming & Sunk-Cost Trap",
        "story": (
            "A Telegram recruiter pays you Rs. 150 for liking 3 videos. Next, they invite you to a 'VIP Merchant Task' "
            "where you must deposit Rs. 5,000 to unlock Rs. 7,500. After you deposit Rs. 5,000, they say your score froze "
            "and demand Rs. 25,000 more to withdraw your earlier money."
        ),
        "options": [
            {
                "label": "Deposit Rs. 25,000 to unlock the Rs. 5,000 you already sent.",
                "is_safe": False,
                "feedback": "Unsafe! This is a classic sunk-cost prepaid task scam. Sending more money only increases your loss.",
            },
            {
                "label": "Stop all payments immediately, preserve chat & UTR screenshots, and report on 1930 and cybercrime.gov.in.",
                "is_safe": True,
                "feedback": "Correct! Genuine employers never ask you to deposit money to withdraw salary or commissions.",
            },
        ],
    },
]


def generate_demo_scam_screenshot() -> bytes:
    """Create a realistic WhatsApp-style fake Police Digital Arrest screenshot PNG in memory."""
    width, height = 780, 960
    img = Image.new("RGB", (width, height), color=(11, 20, 26))
    draw = ImageDraw.Draw(img)

    try:
        font_bold = ImageFont.truetype("arialbd.ttf", 22)
        font_reg = ImageFont.truetype("arial.ttf", 19)
        font_small = ImageFont.truetype("arial.ttf", 15)
    except OSError:
        try:
            font_bold = ImageFont.load_default(size=22)
            font_reg = ImageFont.load_default(size=19)
            font_small = ImageFont.load_default(size=15)
        except TypeError:
            font_bold = ImageFont.load_default()
            font_reg = ImageFont.load_default()
            font_small = ImageFont.load_default()

    # Header bar
    draw.rectangle([0, 0, width, 92], fill=(31, 44, 52))
    draw.ellipse([24, 20, 74, 70], fill=(185, 28, 28))
    draw.text((37, 34), "HQ", fill=(255, 255, 255), font=font_bold)
    draw.text((92, 20), "DCP CYBER CRIME BRANCH (+91-XXXX-8821)", fill=(255, 255, 255), font=font_bold)
    draw.text((92, 52), "online  |  DO NOT DISCONNECT", fill=(250, 204, 21), font=font_small)

    # Bubble 1
    draw.rounded_rectangle([28, 125, 700, 345], radius=16, fill=(32, 44, 51))
    msg1 = (
        "OFFICIAL URGENT NOTICE - CASE ID: CBI/MUM/2026/991\n\n"
        "Your Aadhaar & Mobile Number are linked to an illegal\n"
        "FedEx parcel with narcotics & money laundering.\n"
        "A DIGITAL ARREST WARRANT is active against you."
    )
    draw.multiline_text((48, 145), msg1, fill=(233, 237, 239), font=font_reg, spacing=8)
    draw.text((615, 315), "10:41 AM", fill=(134, 150, 160), font=font_small)

    # Bubble 2
    draw.rounded_rectangle([28, 370, 720, 625], radius=16, fill=(32, 44, 51))
    msg2 = (
        "IMPORTANT CONDITIONS:\n"
        "1. Your bank account will be BLOCKED in 10 MINUTES.\n"
        "2. Stay on video call. DO NOT TELL ANYONE (family or\n"
        "   friends) - secrecy is mandatory under National Security.\n"
        "3. Transfer Rs. 45,000 security deposit immediately to\n"
        "   RBI Verification UPI: rbi.verify.desk@okaxis"
    )
    draw.multiline_text((48, 390), msg2, fill=(254, 240, 138), font=font_reg, spacing=8)
    draw.text((635, 595), "10:42 AM", fill=(134, 150, 160), font=font_small)

    # Victim panic reply
    draw.rounded_rectangle([180, 655, 750, 745], radius=16, fill=(0, 92, 75))
    draw.multiline_text(
        (202, 675),
        "Sir please don't arrest me, I am a student.\nCan I call my father first?",
        fill=(255, 255, 255),
        font=font_reg,
        spacing=6,
    )

    # Bubble 3
    draw.rounded_rectangle([28, 770, 700, 880], radius=16, fill=(127, 29, 29))
    draw.multiline_text(
        (48, 790),
        "NO! If you call anyone we will send local police to\n"
        "your hostel in 15 minutes. Pay right now!",
        fill=(255, 255, 255),
        font=font_bold,
        spacing=8,
    )

    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def generate_demo_wav_alert() -> bytes:
    """Create a valid short WAV audio tone sample for testing audio upload handling."""
    sample_rate = 16000
    duration_sec = 2.0
    freq = 440.0
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        frames = bytearray()
        for i in range(int(sample_rate * duration_sec)):
            val = int(12000 * math.sin(2 * math.pi * freq * i / sample_rate))
            frames.extend(struct.pack("<h", val))
        wf.writeframes(bytes(frames))
    return buf.getvalue()
