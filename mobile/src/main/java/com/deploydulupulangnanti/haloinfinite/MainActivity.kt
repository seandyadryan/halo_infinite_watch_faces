package com.deploydulupulangnanti.haloinfinite

import android.content.ActivityNotFoundException
import android.content.Intent
import android.net.Uri
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.SystemBarStyle
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.animation.Crossfade
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.aspectRatio
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.selectable
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.Typography
import androidx.compose.material3.darkColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private const val SUPPORT = "seandyadryan2@gmail.com"
private const val PRIVACY_URL = "https://seandyadryan.github.io/halo_infinite_watch_faces/"
private const val PACKAGE = "com.deploydulupulangnanti.haloinfinite"

private val Background = Color(0xFF101416)
private val Panel = Color(0xFF171D20)
private val Edge = Color(0xFF313B3D)
private val Foreground = Color(0xFFF3ECE2)
private val Muted = Color(0xFFACB6B4)
private val Gold = Color(0xFFE8B770)
private val Display = FontFamily(Font(R.font.rajdhani_bold, FontWeight.Bold))
private val Body = FontFamily(
    Font(R.font.barlow_regular, FontWeight.Normal),
    Font(R.font.barlow_semibold, FontWeight.SemiBold),
)

private enum class Crew(val label: String, val role: String, val image: Int, val color: Color) {
    Aegis("Aegis", "Deep-space survey", R.drawable.preview_aegis, Gold),
    Tidal("Tidal", "Ocean survey", R.drawable.preview_tidal, Color(0xFF69DDDB)),
    Cinder("Cinder", "Surface operations", R.drawable.preview_cinder, Color(0xFFFF7C59)),
    Vesper("Vesper", "Night navigation", R.drawable.preview_vesper, Color(0xFFC4A3F1)),
}

private enum class Page(val label: String) { Faces("Faces"), Display("Display"), Setup("Setup") }

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge(
            statusBarStyle = SystemBarStyle.dark(android.graphics.Color.TRANSPARENT),
            navigationBarStyle = SystemBarStyle.dark(android.graphics.Color.TRANSPARENT),
        )
        setContent { OrbitalShift() }
    }
}

@Composable
private fun OrbitalShift() {
    var page by rememberSaveable { mutableStateOf(Page.Faces) }
    var selected by rememberSaveable { mutableStateOf(Crew.Aegis) }
    var ambient by rememberSaveable { mutableStateOf(false) }

    MaterialTheme(
        colorScheme = darkColorScheme(
            primary = Gold, onPrimary = Color(0xFF21150A), background = Background,
            onBackground = Foreground, surface = Panel, onSurface = Foreground,
            onSurfaceVariant = Muted, outline = Edge,
        ),
        typography = Typography(
            bodyLarge = TextStyle(fontFamily = Body, fontSize = 17.sp, lineHeight = 23.sp),
            bodyMedium = TextStyle(fontFamily = Body, fontSize = 15.sp, lineHeight = 20.sp),
            labelLarge = TextStyle(fontFamily = Body, fontWeight = FontWeight.SemiBold, fontSize = 15.sp),
        ),
    ) {
        Scaffold(containerColor = Background) { insets ->
            Column(Modifier.fillMaxSize().padding(insets)) {
                Header(page) { page = it }
                BoxWithConstraints(Modifier.weight(1f).fillMaxWidth(), contentAlignment = Alignment.TopCenter) {
                    val wide = maxWidth >= 700.dp
                    val margin = if (wide) 36.dp else 20.dp
                    when (page) {
                        Page.Faces -> {
                            val content = Modifier.widthIn(max = 1112.dp).fillMaxWidth()
                                .verticalScroll(rememberScrollState()).padding(horizontal = margin, vertical = 18.dp)
                            if (wide) {
                                Row(content, horizontalArrangement = Arrangement.spacedBy(28.dp)) {
                                    FacePanel(selected, false, Modifier.weight(1.15f), 340)
                                    Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(16.dp)) {
                                        FacesTitle()
                                        Roster(selected) { selected = it }
                                        Text("To apply a character, use Customize on your watch.", color = Muted,
                                            style = MaterialTheme.typography.bodyMedium)
                                    }
                                }
                            } else {
                                Column(content, verticalArrangement = Arrangement.spacedBy(12.dp)) {
                                    FacesTitle()
                                    FacePanel(selected, false, Modifier.fillMaxWidth(), 232)
                                    Roster(selected) { selected = it }
                                    Text("To apply a character, use Customize on your watch.", color = Muted,
                                        style = MaterialTheme.typography.bodyMedium)
                                }
                            }
                        }
                        Page.Display -> DisplayPage(selected, ambient, wide, { ambient = it }, margin)
                        Page.Setup -> SetupPage(wide, margin)
                    }
                }
            }
        }
    }
}

@Composable
private fun Header(page: Page, onPage: (Page) -> Unit) {
    Column(
        Modifier.fillMaxWidth().background(Color(0xFF131819)),
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        BoxWithConstraints(Modifier.widthIn(max = 1112.dp).fillMaxWidth()) {
            if (maxWidth >= 700.dp) {
                Row(
                    Modifier.fillMaxWidth().padding(horizontal = 36.dp, vertical = 8.dp),
                    horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically,
                ) {
                    Brand()
                    PageTabs(page, onPage)
                }
            } else {
                Column(Modifier.fillMaxWidth().padding(horizontal = 20.dp)) {
                    Box(Modifier.padding(top = 8.dp, bottom = 4.dp)) { Brand() }
                    PageTabs(page, onPage)
                }
            }
        }
        HorizontalDivider(color = Edge)
    }
}

@Composable
private fun Brand() {
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        Canvas(Modifier.size(23.dp)) {
            val unit = size.minDimension / 24
            val center = Offset(12 * unit, 6 * unit)
            drawLine(Gold, Offset(2 * unit, 16 * unit), center, 2 * unit)
            drawLine(Gold, center, Offset(22 * unit, 16 * unit), 2 * unit)
            drawCircle(Gold, 1.5f * unit, Offset(12 * unit, 15 * unit))
        }
        Text("ORBITAL SHIFT", color = Foreground, fontFamily = Display, fontWeight = FontWeight.Bold,
            fontSize = 21.sp, letterSpacing = 1.7.sp)
    }
}

@Composable
private fun PageTabs(page: Page, onPage: (Page) -> Unit) {
    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        Page.entries.forEach { tab ->
            val active = tab == page
            Column(
                Modifier.widthIn(min = 76.dp).height(48.dp)
                    .selectable(active, role = Role.Tab) { onPage(tab) },
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Box(Modifier.weight(1f), contentAlignment = Alignment.Center) {
                    Text(tab.label, color = if (active) Foreground else Muted,
                        style = MaterialTheme.typography.labelLarge)
                }
                Box(Modifier.width(38.dp).height(2.dp).background(if (active) Gold else Color.Transparent))
            }
        }
    }
}

@Composable
private fun FacesTitle() {
    Column(verticalArrangement = Arrangement.spacedBy(3.dp)) {
        Label("WEAR OS WATCH FACE")
        Heading("Choose your pilot")
        Text("Four expedition suits, each with its own dial.", color = Muted,
            style = MaterialTheme.typography.bodyMedium)
    }
}

@Composable
private fun FacePanel(selected: Crew, ambient: Boolean, modifier: Modifier, diameter: Int) {
    val color = if (ambient) Color(0xFF9AA5A1) else selected.color
    Surface(
        modifier = modifier,
        color = Panel,
        shape = RoundedCornerShape(16.dp),
        border = BorderStroke(1.dp, Edge),
    ) {
        Column(
            Modifier.fillMaxWidth().background(
                Brush.verticalGradient(listOf(color.copy(alpha = .09f), Panel.copy(alpha = 0f))),
            ).padding(horizontal = 14.dp, vertical = 9.dp),
        ) {
            Text(if (ambient) "AMBIENT PREVIEW" else "DIAL PREVIEW", color = color,
                fontFamily = Body, fontSize = 11.sp, fontWeight = FontWeight.SemiBold, letterSpacing = 1.4.sp)
            Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) {
                Crossfade(
                    targetState = if (ambient) R.drawable.preview_ambient else selected.image,
                    label = "Dial",
                ) { id ->
                    Image(
                        painter = painterResource(id),
                        contentDescription = if (ambient) "Ambient watch face, sample time 08:28"
                            else "${selected.label} watch face, sample time 08:28",
                        modifier = Modifier.widthIn(max = diameter.dp).fillMaxWidth()
                            .aspectRatio(1f).clip(CircleShape),
                    )
                }
            }
            Row(
                Modifier.fillMaxWidth().padding(top = 8.dp, bottom = 2.dp),
                verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.SpaceBetween,
            ) {
                Text(if (ambient) "Time + date" else selected.label, color = Foreground,
                    fontFamily = Display, fontWeight = FontWeight.Bold, fontSize = 24.sp)
                Text(if (ambient) "Always-on display" else selected.role, color = Muted,
                    style = MaterialTheme.typography.bodyMedium)
            }
        }
    }
}

@Composable
private fun Roster(selected: Crew, onChange: (Crew) -> Unit) {
    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        Crew.entries.chunked(2).forEach { crew ->
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                crew.forEach { member ->
                    val active = selected == member
                    val shape = RoundedCornerShape(10.dp)
                    Row(
                        Modifier.weight(1f).clip(shape)
                            .background(if (active) member.color.copy(alpha = .10f) else Panel)
                            .border(1.dp, if (active) member.color.copy(alpha = .74f) else Edge, shape)
                            .selectable(selected = active, role = Role.RadioButton) { onChange(member) }
                            .padding(horizontal = 8.dp, vertical = 7.dp),
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Image(painterResource(member.image), contentDescription = null,
                            modifier = Modifier.size(34.dp).clip(CircleShape))
                        Text(member.label, Modifier.weight(1f), color = Foreground,
                            style = MaterialTheme.typography.labelLarge)
                        Canvas(Modifier.size(10.dp)) {
                            val radius = size.minDimension / 2
                            drawCircle(if (active) member.color else Edge, radius - 1.dp.toPx(),
                                style = Stroke(width = 1.dp.toPx()))
                            if (active) drawCircle(member.color, radius / 2)
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun DisplayPage(selected: Crew, ambient: Boolean, wide: Boolean, onChange: (Boolean) -> Unit,
                        margin: androidx.compose.ui.unit.Dp) {
    val layout = Modifier.widthIn(max = 1112.dp).fillMaxWidth().verticalScroll(rememberScrollState())
        .padding(horizontal = margin, vertical = 18.dp)
    if (wide) {
        Row(layout, horizontalArrangement = Arrangement.spacedBy(28.dp)) {
            FacePanel(selected, ambient, Modifier.weight(1.1f), 330)
            DisplayDetails(Modifier.weight(1f), ambient, onChange)
        }
    } else {
        Column(layout, verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Label("WATCH DISPLAY")
            Heading("At a glance")
            ModeTabs(ambient, onChange)
            FacePanel(selected, ambient, Modifier.fillMaxWidth(), 208)
            ModeNotes(ambient)
        }
    }
}

@Composable
private fun DisplayDetails(modifier: Modifier, ambient: Boolean, onChange: (Boolean) -> Unit) {
    Column(modifier, verticalArrangement = Arrangement.spacedBy(13.dp)) {
        Label("WATCH DISPLAY")
        Heading("At a glance")
        ModeTabs(ambient, onChange)
        ModeNotes(ambient)
    }
}

@Composable
private fun ModeTabs(ambient: Boolean, onChange: (Boolean) -> Unit) {
    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        listOf(false to "Active", true to "Always-on").forEach { (mode, label) ->
            val shape = RoundedCornerShape(10.dp)
            Box(
                Modifier.weight(1f).height(48.dp).clip(shape)
                    .background(if (mode == ambient) Gold.copy(alpha = .14f) else Panel)
                    .border(1.dp, if (mode == ambient) Gold else Edge, shape)
                    .selectable(mode == ambient, role = Role.Tab) { onChange(mode) },
                contentAlignment = Alignment.Center,
            ) {
                Text(label, color = if (mode == ambient) Gold else Muted,
                    style = MaterialTheme.typography.labelLarge)
            }
        }
    }
}

@Composable
private fun ModeNotes(ambient: Boolean) {
    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
        if (ambient) {
            Fact("Time and date", "A dim clock stays visible when Always On Display is enabled on your watch.")
        } else {
            Fact("Battery", "Watch charge as a percentage, with a matching gauge on the left.")
            Fact("Steps", "Today's step total. The right gauge shows progress toward your daily goal.")
            Fact("Date", "Day of the month, using the watch's local time.")
        }
    }
}

@Composable
private fun SetupPage(wide: Boolean, margin: androidx.compose.ui.unit.Dp) {
    val context = LocalContext.current
    var linkUnavailable by rememberSaveable { mutableStateOf(false) }
    val play = "https://play.google.com/store/apps/details?id=$PACKAGE"
    val open: (String) -> Unit = { destination ->
        try {
            context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(destination)))
            linkUnavailable = false
        } catch (_: ActivityNotFoundException) {
            linkUnavailable = true
        }
    }
    val layout = Modifier.widthIn(max = 1112.dp).fillMaxWidth().verticalScroll(rememberScrollState())
        .padding(horizontal = margin, vertical = 18.dp)
    val steps: @Composable () -> Unit = {
        Column(verticalArrangement = Arrangement.spacedBy(9.dp)) {
            SetupStep("1", "Install on your watch", "Open Google Play on the watch and install Orbital Shift.")
            SetupStep("2", "Select the face", "Touch and hold the current face. Add Orbital Shift from the watch face picker.")
            SetupStep("3", "Choose your character", "Open Customize, select a character and press the watch back button to finish.")
        }
    }
    val links: @Composable () -> Unit = {
        Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Button(onClick = { open(play) }, modifier = Modifier.fillMaxWidth().height(48.dp),
                colors = ButtonDefaults.buttonColors()) { Text("Open Google Play") }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                OutlinedButton({ open(PRIVACY_URL) }, Modifier.weight(1f).height(48.dp),
                    border = BorderStroke(1.dp, Edge)) { Text("Privacy") }
                OutlinedButton({ open("mailto:$SUPPORT") }, Modifier.weight(1f).height(48.dp),
                    border = BorderStroke(1.dp, Edge)) { Text("Support") }
            }
            if (linkUnavailable) Text("No app could open this link.", color = Muted)
        }
    }
    if (wide) {
        Row(layout, horizontalArrangement = Arrangement.spacedBy(28.dp)) {
            Column(Modifier.weight(.9f), verticalArrangement = Arrangement.spacedBy(14.dp)) {
                Label("SETUP")
                Heading("Set up your watch")
                Text("For round Wear OS 4+ watches, including Galaxy Watch7.", color = Muted)
                links()
            }
            Box(Modifier.weight(1.1f)) { steps() }
        }
    } else {
        Column(layout, verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Label("SETUP")
            Heading("Set up your watch")
            Text("For round Wear OS 4+ watches, including Galaxy Watch7.", color = Muted)
            steps()
            links()
        }
    }
}

@Composable
private fun Fact(title: String, detail: String) {
    Surface(color = Panel, shape = RoundedCornerShape(10.dp), border = BorderStroke(1.dp, Edge)) {
        Column(Modifier.fillMaxWidth().padding(horizontal = 13.dp, vertical = 9.dp)) {
            Text(title, color = Foreground, style = MaterialTheme.typography.labelLarge)
            Text(detail, color = Muted, style = MaterialTheme.typography.bodyMedium)
        }
    }
}

@Composable
private fun SetupStep(number: String, title: String, detail: String) {
    Surface(color = Panel, shape = RoundedCornerShape(10.dp), border = BorderStroke(1.dp, Edge)) {
        Row(Modifier.fillMaxWidth().padding(12.dp), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Box(Modifier.size(28.dp).background(Gold.copy(alpha = .13f), CircleShape),
                contentAlignment = Alignment.Center) {
                Text(number, color = Gold, fontFamily = Display, fontWeight = FontWeight.Bold, fontSize = 19.sp)
            }
            Column {
                Text(title, color = Foreground, style = MaterialTheme.typography.labelLarge)
                Spacer(Modifier.height(2.dp))
                Text(detail, color = Muted, style = MaterialTheme.typography.bodyMedium)
            }
        }
    }
}

@Composable
private fun Label(value: String) {
    Text(value, color = Gold, fontFamily = Body, fontWeight = FontWeight.SemiBold,
        fontSize = 11.sp, letterSpacing = 1.7.sp)
}

@Composable
private fun Heading(value: String) {
    Text(value, color = Foreground, fontFamily = Display, fontWeight = FontWeight.Bold,
        fontSize = 39.sp, lineHeight = 38.sp)
}

@Preview(widthDp = 400, heightDp = 780)
@Composable
private fun PhonePreview() = OrbitalShift()

@Preview(widthDp = 1000, heightDp = 650)
@Composable
private fun LargeScreenPreview() = OrbitalShift()
